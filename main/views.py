from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import redirect, render

from bookings.models import Booking
from cars.models import Car


def home(request):
    featured = Car.objects.filter(is_available=True).select_related('brand', 'category')[:6]
    return render(request, 'main/home.html', {'featured_cars': featured})


def about(request):
    return render(request, 'main/about.html')


def contacts(request):
    return render(request, 'main/contacts.html')


@login_required
def manager_dashboard(request):
    if not (request.user.is_staff or request.user.username.lower() == 'manager'):
        messages.error(request, 'Доступ к панели менеджера ограничен.')
        return redirect('main:home')

    booking_qs = Booking.objects.select_related('car', 'user')
    context = {
        'active_count': booking_qs.filter(status='active').count(),
        'pending_count': booking_qs.filter(status='pending').count(),
        'confirmed_count': booking_qs.filter(status='confirmed').count(),
        'completed_count': booking_qs.filter(status='completed').count(),
        'revenue_total': booking_qs.filter(status__in=('active', 'completed')).aggregate(total=Sum('final_price'))['total'] or 0,
        'latest_bookings': booking_qs.order_by('-created_at')[:8],
    }
    return render(request, 'main/manager_dashboard.html', context)
