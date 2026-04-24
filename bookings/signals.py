from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import Booking


@receiver(post_delete, sender=Booking)
def sync_car_status_after_booking_delete(sender, instance, **kwargs):
    """
    После удаления брони возвращаем машине корректный статус.
    Нужен для кейса удаления из админки/истории, чтобы авто снова
    появлялось в каталоге, если активных броней больше нет.
    """
    car = instance.car
    has_active_bookings = Booking.objects.filter(
        car=car,
        status__in=('confirmed', 'active'),
    ).exists()

    if has_active_bookings:
        car.status = 'rented'
        car.is_available = False
    elif car.status != 'maintenance':
        car.status = 'available'
        car.is_available = True

    car.save(update_fields=['status', 'is_available'])
