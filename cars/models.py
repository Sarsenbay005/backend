from django.db import models
from django.utils.text import slugify
from django.conf import settings


class Brand(models.Model):
    name = models.CharField('Название', max_length=100)
    slug = models.SlugField('Slug', max_length=100, unique=True, blank=True)

    class Meta:
        verbose_name = 'Бренд'
        verbose_name_plural = 'Бренды'
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField('Название', max_length=100)
    slug = models.SlugField('Slug', max_length=100, unique=True, blank=True)

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Car(models.Model):
    TRANSMISSION_CHOICES = [
        ('manual', 'Механика'),
        ('automatic', 'Автомат'),
        ('robot', 'Робот'),
        ('cvt', 'Вариатор'),
    ]
    FUEL_CHOICES = [
        ('petrol', 'Бензин'),
        ('diesel', 'Дизель'),
        ('electric', 'Электро'),
        ('hybrid', 'Гибрид'),
    ]
    STATUS_CHOICES = [
        ('available', 'Доступен'),
        ('rented', 'Арендован'),
        ('maintenance', 'На обслуживании'),
    ]

    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name='cars', verbose_name='Бренд')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='cars', verbose_name='Категория')
    title = models.CharField('Название', max_length=200)
    slug = models.SlugField('Slug', max_length=250, unique=True, blank=True)
    model = models.CharField('Модель', max_length=100)
    year = models.PositiveIntegerField('Год выпуска')
    transmission = models.CharField('КПП', max_length=20, choices=TRANSMISSION_CHOICES)
    fuel_type = models.CharField('Тип топлива', max_length=20, choices=FUEL_CHOICES)
    color = models.CharField('Цвет', max_length=50, blank=True)
    seats = models.PositiveSmallIntegerField('Мест', default=5)
    price_per_day = models.DecimalField('Цена за день (₸)', max_digits=10, decimal_places=0)
    image = models.ImageField('Фото', upload_to='cars/', blank=True, null=True)
    description = models.TextField('Описание', blank=True)
    is_available = models.BooleanField('Доступен для аренды', default=True)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='available')
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)

    class Meta:
        verbose_name = 'Автомобиль'
        verbose_name_plural = 'Автомобили'
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            base = f"{self.brand.name}-{self.model}-{self.year}"
            self.slug = slugify(base, allow_unicode=True)
        # Поддерживаем согласованность статуса авто и бронирований.
        has_active_bookings = False
        if self.pk:
            has_active_bookings = self.bookings.filter(status__in=('confirmed', 'active')).exists()

        if has_active_bookings:
            self.status = 'rented'
            self.is_available = False
        elif self.status == 'maintenance':
            self.is_available = False
        elif self.status in ('available', 'rented'):
            # Если нет активных броней, авто не должно оставаться "rented".
            self.status = 'available'
            self.is_available = True

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.brand.name} {self.model} ({self.year})"

    @property
    def display_status(self):
        return dict(self.STATUS_CHOICES).get(self.status, self.status)


class Favorite(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='favorite_cars',
        verbose_name='Пользователь',
    )
    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        related_name='favorites',
        verbose_name='Автомобиль',
    )
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)

    class Meta:
        verbose_name = 'Избранное'
        verbose_name_plural = 'Избранное'
        unique_together = ('user', 'car')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} -> {self.car}'


class Review(models.Model):
    RATING_CHOICES = [(i, f'{i}★') for i in range(1, 6)]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='car_reviews',
        verbose_name='Пользователь',
    )
    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Автомобиль',
    )
    rating = models.PositiveSmallIntegerField('Оценка', choices=RATING_CHOICES)
    text = models.TextField('Отзыв', max_length=600)
    created_at = models.DateTimeField('Дата отзыва', auto_now_add=True)

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        unique_together = ('user', 'car')
        ordering = ['-created_at']

    def __str__(self):
        return f'Отзыв {self.user.username} для {self.car}'
