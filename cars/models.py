from django.db import models
from django.utils.text import slugify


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
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.brand.name} {self.model} ({self.year})"

    @property
    def display_status(self):
        return dict(self.STATUS_CHOICES).get(self.status, self.status)
