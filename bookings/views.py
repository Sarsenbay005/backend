from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from .models import Booking
from .forms import BookingForm
from cars.models import Car


@login_required
def booking_list(request):
    bookings = Booking.objects.filter(user=request.user).select_related('car').order_by('-created_at')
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
            days = (booking.end_date - booking.start_date).days + 1
            booking.total_price = days * car.price_per_day
            booking.save()
            messages.success(request, f'Бронирование оформлено. Итого: {booking.total_price:,.0f} ₸')
            return redirect('bookings:list')
        else:
            for err in form.non_field_errors():
                messages.error(request, err)
    else:
        form = BookingForm(car=car)
    return render(request, 'bookings/booking_form.html', {'form': form, 'car': car})


@login_required
def booking_cancel(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    if booking.status != 'pending':
        messages.error(request, 'Отменить можно только бронирование со статусом «Ожидает подтверждения».')
        return redirect('bookings:list')
    booking.status = 'cancelled'
    booking.save()
    messages.success(request, 'Бронирование отменено.')
    return redirect('bookings:list')
