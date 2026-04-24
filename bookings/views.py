from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from cars.models import Car
from .forms import BookingForm
from .models import Booking


@login_required
def booking_list(request):
    bookings = Booking.objects.filter(user=request.user).select_related('car').order_by('-created_at')
    for booking in bookings:
        booking.sync_runtime_status()
        booking.sync_car_status()
    return render(request, 'bookings/booking_list.html', {'bookings': bookings})


@login_required
def booking_create(request, car_slug):
    car = get_object_or_404(Car, slug=car_slug)

    if not car.is_available or car.status != 'available':
        messages.error(request, 'Этот автомобиль сейчас недоступен для аренды.')
        return redirect('cars:detail', slug=car_slug)

    if request.method == 'POST':
        form = BookingForm(request.POST, car=car)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.car = car
            booking.promo_code = form.cleaned_data.get('promo_obj') or None
            try:
                booking.save()
            except ValidationError as exc:
                # Модельная валидация (например, пересечение дат) не должна падать 500.
                if hasattr(exc, "message_dict"):
                    for field, errors in exc.message_dict.items():
                        if field == "__all__":
                            for error in errors:
                                form.add_error(None, error)
                        else:
                            for error in errors:
                                form.add_error(field, error)
                else:
                    form.add_error(None, str(exc))
            else:
                if booking.discount_amount:
                    messages.success(
                        request,
                        f'Бронирование оформлено. Сумма: {booking.total_price:,.0f} ₸, скидка: {booking.discount_amount:,.0f} ₸, к оплате: {booking.final_price:,.0f} ₸',
                    )
                else:
                    messages.success(request, f'Бронирование оформлено. К оплате: {booking.final_price:,.0f} ₸')
                return redirect('bookings:list')

        for err in form.non_field_errors():
            messages.error(request, err)
    else:
        form = BookingForm(car=car)

    return render(request, 'bookings/booking_form.html', {'form': form, 'car': car})


@login_required
@require_POST
def booking_cancel(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    if not booking.can_user_cancel():
        messages.error(request, 'Отмена доступна только для неподтвержденных броней минимум за 1 день до начала аренды.')
        return redirect('bookings:list')

    booking.status = 'cancelled'
    booking.save(update_fields=['status'])
    booking.sync_car_status()
    messages.success(request, 'Бронирование отменено.')
    return redirect('bookings:list')
