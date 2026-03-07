from django.db import models
from django.conf import settings
from cars.models import Car


class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Ожидает подтверждения'),
        ('confirmed', 'Подтверждено'),
        ('cancelled', 'Отменено'),
        ('completed', 'Завершено'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings',
        verbose_name='Пользователь'
    )
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='bookings', verbose_name='Автомобиль')
    start_date = models.DateField('Дата начала')
    end_date = models.DateField('Дата окончания')
    total_price = models.DecimalField('Итого (₸)', max_digits=12, decimal_places=0, null=True, blank=True)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Бронирование'
        verbose_name_plural = 'Бронирования'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} — {self.car} ({self.start_date} — {self.end_date})"

    @property
    def display_status(self):
        return dict(self.STATUS_CHOICES).get(self.status, self.status)

    def days_count(self):
        return (self.end_date - self.start_date).days + 1
