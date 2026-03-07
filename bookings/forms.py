from django import forms
from django.core.exceptions import ValidationError
from datetime import date
from .models import Booking
from cars.models import Car


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ('start_date', 'end_date')
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }
        labels = {
            'start_date': 'Дата начала',
            'end_date': 'Дата окончания',
        }

    def __init__(self, *args, car=None, **kwargs):
        self.car = car
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get('start_date')
        end = cleaned.get('end_date')
        if not start or not end:
            return cleaned
        if end < start:
            raise ValidationError('Дата окончания не может быть раньше даты начала.')
        if start < date.today():
            raise ValidationError('Дата начала не может быть в прошлом.')
        if not self.car or not self.car.is_available or self.car.status != 'available':
            raise ValidationError('Этот автомобиль сейчас недоступен для аренды.')
        # Проверка пересечения с другими подтверждёнными/ожидающими бронированиями
        overlapping = Booking.objects.filter(
            car=self.car
        ).exclude(
            status__in=('cancelled', 'completed')
        ).filter(
            start_date__lte=end,
            end_date__gte=start
        )
        if overlapping.exists():
            raise ValidationError('На выбранные даты автомобиль уже забронирован.')
        return cleaned
