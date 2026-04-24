from datetime import date

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from cars.models import Car


class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Ожидает подтверждения'),
        ('confirmed', 'Подтверждено'),
        ('active', 'В аренде'),
        ('cancelled', 'Отменено'),
        ('completed', 'Завершено'),
    ]
    USER_CANCELABLE_STATUSES = ('pending',)

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings',
        verbose_name='Пользователь',
    )
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='bookings', verbose_name='Автомобиль')
    promo_code = models.ForeignKey(
        'PromoCode',
        on_delete=models.SET_NULL,
        related_name='bookings',
        verbose_name='Промокод',
        null=True,
        blank=True,
    )
    start_date = models.DateField('Дата начала')
    end_date = models.DateField('Дата окончания')
    total_price = models.DecimalField('Итого (₸)', max_digits=12, decimal_places=0, null=True, blank=True)
    discount_amount = models.DecimalField('Скидка (₸)', max_digits=12, decimal_places=0, default=0)
    final_price = models.DecimalField('К оплате (₸)', max_digits=12, decimal_places=0, null=True, blank=True)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Бронирование'
        verbose_name_plural = 'Бронирования'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.car} ({self.start_date} - {self.end_date})"

    @property
    def display_status(self):
        return dict(self.STATUS_CHOICES).get(self.status, self.status)

    def days_count(self):
        return (self.end_date - self.start_date).days + 1

    def can_user_cancel(self):
        if self.status not in self.USER_CANCELABLE_STATUSES:
            return False
        # Отмена доступна минимум за 1 день до начала аренды.
        return self.start_date > date.today()

    def sync_runtime_status(self):
        """
        Автоматически переводит бронь между runtime-статусами по датам.
        """
        today = date.today()
        if self.status == 'confirmed' and self.start_date <= today <= self.end_date:
            self.status = 'active'
            self.save(update_fields=['status'])
        elif self.status == 'active' and today > self.end_date:
            self.status = 'completed'
            self.save(update_fields=['status'])

    def clean(self):
        if not self.start_date or not self.end_date:
            return

        if self.end_date < self.start_date:
            raise ValidationError('Дата окончания не может быть раньше даты начала.')

        # Ограничение на прошлую дату применяем только при создании новой брони.
        # Иначе админ не сможет редактировать/подтверждать исторические записи.
        if not self.pk and self.start_date < date.today():
            raise ValidationError('Дата начала не может быть в прошлом.')

        if not self.car_id:
            return

        overlapping = Booking.objects.filter(
            car_id=self.car_id,
            start_date__lte=self.end_date,
            end_date__gte=self.start_date,
        ).exclude(status__in=('cancelled', 'completed'))

        if self.pk:
            overlapping = overlapping.exclude(pk=self.pk)

        if overlapping.exists():
            raise ValidationError('На выбранные даты автомобиль уже забронирован.')

        if self.days_count() > 30:
            raise ValidationError('Максимальный срок аренды за одно бронирование — 30 дней.')

    def save(self, *args, **kwargs):
        # Если дата начала уже наступила, подтвержденная бронь сразу становится активной.
        if self.start_date and self.end_date:
            today = date.today()
            if self.status == 'confirmed' and self.start_date <= today <= self.end_date:
                self.status = 'active'
            elif self.status == 'active' and today > self.end_date:
                self.status = 'completed'

        self.full_clean()
        if self.car_id and self.start_date and self.end_date:
            self.total_price = self.days_count() * self.car.price_per_day
            if self.promo_code and self.promo_code.is_valid_for_date(date.today()):
                self.discount_amount = round(self.total_price * self.promo_code.discount_percent / 100)
            else:
                self.discount_amount = 0
            self.final_price = self.total_price - self.discount_amount
        super().save(*args, **kwargs)

    def sync_car_status(self):
        if self.status in ('confirmed', 'active'):
            self.car.status = 'rented'
            self.car.is_available = False
        elif self.status in ('cancelled', 'completed'):
            has_other_confirmed = Booking.objects.filter(
                car=self.car,
                status__in=('confirmed', 'active'),
            ).exclude(pk=self.pk).exists()
            if not has_other_confirmed:
                self.car.status = 'available'
                self.car.is_available = True
        self.car.save(update_fields=['status', 'is_available'])


class PromoCode(models.Model):
    code = models.CharField('Код', max_length=30, unique=True)
    discount_percent = models.PositiveSmallIntegerField('Скидка (%)')
    is_active = models.BooleanField('Активен', default=True)
    valid_from = models.DateField('Действует с', null=True, blank=True)
    valid_to = models.DateField('Действует до', null=True, blank=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Промокод'
        verbose_name_plural = 'Промокоды'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.code} ({self.discount_percent}%)'

    def is_valid_for_date(self, target_date):
        if not self.is_active:
            return False
        if self.valid_from and target_date < self.valid_from:
            return False
        if self.valid_to and target_date > self.valid_to:
            return False
        return True
