from django import forms
from django.core.exceptions import ValidationError
from datetime import date

from .models import Booking, PromoCode


class BookingForm(forms.ModelForm):
    promo_code_input = forms.CharField(
        required=False,
        label='Промокод',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Например: STUDENT10'}),
    )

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

        promo_code_value = cleaned.get('promo_code_input', '').strip().upper()
        if promo_code_value:
            promo = PromoCode.objects.filter(code__iexact=promo_code_value).first()
            if not promo or not promo.is_valid_for_date(date.today()):
                raise ValidationError('Промокод недействителен или истек.')
            cleaned['promo_obj'] = promo

        return cleaned
