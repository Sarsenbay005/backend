from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase

from bookings.models import Booking
from cars.models import Brand, Car, Category


class BookingModelTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='u1', password='pass12345')
        self.brand = Brand.objects.create(name='Toyota', slug='toyota-test')
        self.category = Category.objects.create(name='Sedan', slug='sedan-test')
        self.car = Car.objects.create(
            brand=self.brand,
            category=self.category,
            title='Toyota Camry Test',
            model='Camry',
            year=2022,
            transmission='automatic',
            fuel_type='petrol',
            color='White',
            seats=5,
            price_per_day=20000,
            status='available',
            is_available=True,
        )

    def test_total_price_calculated_automatically(self):
        booking = Booking.objects.create(
            user=self.user,
            car=self.car,
            start_date=date.today() + timedelta(days=1),
            end_date=date.today() + timedelta(days=3),
            status='pending',
        )
        self.assertEqual(booking.total_price, 60000)

    def test_overlapping_booking_validation(self):
        Booking.objects.create(
            user=self.user,
            car=self.car,
            start_date=date.today() + timedelta(days=2),
            end_date=date.today() + timedelta(days=4),
            status='pending',
        )
        with self.assertRaises(Exception):
            Booking.objects.create(
                user=self.user,
                car=self.car,
                start_date=date.today() + timedelta(days=3),
                end_date=date.today() + timedelta(days=5),
                status='pending',
            )

    def test_sync_car_status_confirmed(self):
        booking = Booking.objects.create(
            user=self.user,
            car=self.car,
            start_date=date.today() + timedelta(days=1),
            end_date=date.today() + timedelta(days=2),
            status='confirmed',
        )
        booking.sync_car_status()
        self.car.refresh_from_db()
        self.assertEqual(self.car.status, 'rented')
        self.assertFalse(self.car.is_available)

    def test_car_cannot_become_available_with_active_booking(self):
        booking = Booking.objects.create(
            user=self.user,
            car=self.car,
            start_date=date.today(),
            end_date=date.today() + timedelta(days=1),
            status='active',
        )
        booking.sync_car_status()
        self.car.refresh_from_db()

        # Попытка вручную сделать авто доступным должна быть отклонена синхронизацией.
        self.car.status = 'available'
        self.car.is_available = True
        self.car.save()
        self.car.refresh_from_db()

        self.assertEqual(self.car.status, 'rented')
        self.assertFalse(self.car.is_available)


class BookingViewTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='u2', password='pass12345')
        self.brand = Brand.objects.create(name='Honda', slug='honda-test')
        self.category = Category.objects.create(name='SUV', slug='suv-test')
        self.car = Car.objects.create(
            brand=self.brand,
            category=self.category,
            title='Honda CRV Test',
            model='CRV',
            year=2023,
            transmission='automatic',
            fuel_type='petrol',
            color='Black',
            seats=5,
            price_per_day=30000,
            status='available',
            is_available=True,
        )

    def test_booking_create_requires_login(self):
        response = self.client.get(f'/bookings/create/{self.car.slug}/')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/users/login/', response.url)

    def test_booking_cancel_post_only(self):
        self.client.login(username='u2', password='pass12345')
        booking = Booking.objects.create(
            user=self.user,
            car=self.car,
            start_date=date.today() + timedelta(days=1),
            end_date=date.today() + timedelta(days=1),
            status='pending',
        )
        response = self.client.get(f'/bookings/{booking.pk}/cancel/')
        self.assertEqual(response.status_code, 405)
