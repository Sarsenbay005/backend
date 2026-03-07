"""
Команда для загрузки тестовых данных: бренды, категории, автомобили.
Запуск: python manage.py load_cars
"""
from django.core.management.base import BaseCommand
from cars.models import Brand, Category, Car


class Command(BaseCommand):
    help = 'Загружает тестовые бренды, категории и автомобили'

    def handle(self, *args, **options):
        brands_data = [
            {'name': 'Toyota', 'slug': 'toyota'},
            {'name': 'Honda', 'slug': 'honda'},
            {'name': 'BMW', 'slug': 'bmw'},
            {'name': 'Mercedes-Benz', 'slug': 'mercedes-benz'},
            {'name': 'Hyundai', 'slug': 'hyundai'},
            {'name': 'Kia', 'slug': 'kia'},
        ]
        for b in brands_data:
            brand, _ = Brand.objects.get_or_create(slug=b['slug'], defaults={'name': b['name']})
            self.stdout.write(f'Бренд: {brand.name}')

        categories_data = [
            {'name': 'Economy', 'slug': 'economy'},
            {'name': 'Sedan', 'slug': 'sedan'},
            {'name': 'SUV', 'slug': 'suv'},
            {'name': 'Business', 'slug': 'business'},
            {'name': 'Premium', 'slug': 'premium'},
            {'name': 'Hatchback', 'slug': 'hatchback'},
        ]
        for c in categories_data:
            cat, _ = Category.objects.get_or_create(slug=c['slug'], defaults={'name': c['name']})
            self.stdout.write(f'Категория: {cat.name}')

        cars_data = [
            {'brand': 'Toyota', 'category': 'Sedan', 'title': 'Toyota Camry 2022', 'model': 'Camry', 'year': 2022,
             'transmission': 'automatic', 'fuel_type': 'petrol', 'color': 'Белый', 'seats': 5, 'price_per_day': 25000,
             'description': 'Надёжный седан для города и трассы.'},
            {'brand': 'Toyota', 'category': 'SUV', 'title': 'Toyota RAV4 2023', 'model': 'RAV4', 'year': 2023,
             'transmission': 'automatic', 'fuel_type': 'petrol', 'color': 'Серебристый', 'seats': 5, 'price_per_day': 35000,
             'description': 'Компактный кроссовер с полным приводом.'},
            {'brand': 'Honda', 'category': 'Sedan', 'title': 'Honda Accord 2021', 'model': 'Accord', 'year': 2021,
             'transmission': 'automatic', 'fuel_type': 'petrol', 'color': 'Чёрный', 'seats': 5, 'price_per_day': 28000,
             'description': 'Просторный и комфортный седан бизнес-класса.'},
            {'brand': 'Hyundai', 'category': 'Economy', 'title': 'Hyundai Solaris 2022', 'model': 'Solaris', 'year': 2022,
             'transmission': 'automatic', 'fuel_type': 'petrol', 'color': 'Серый', 'seats': 5, 'price_per_day': 15000,
             'description': 'Популярный бюджетный седан для повседневных поездок.'},
            {'brand': 'Kia', 'category': 'Hatchback', 'title': 'Kia Rio 2023', 'model': 'Rio', 'year': 2023,
             'transmission': 'manual', 'fuel_type': 'petrol', 'color': 'Белый', 'seats': 5, 'price_per_day': 14000,
             'description': 'Компактный хэтчбек с экономичным двигателем.'},
            {'brand': 'BMW', 'category': 'Premium', 'title': 'BMW 5 Series 2022', 'model': '530', 'year': 2022,
             'transmission': 'automatic', 'fuel_type': 'petrol', 'color': 'Синий', 'seats': 5, 'price_per_day': 55000,
             'description': 'Представительский седан с отличной динамикой.'},
            {'brand': 'Mercedes-Benz', 'category': 'Business', 'title': 'Mercedes E-Class 2021', 'model': 'E 200', 'year': 2021,
             'transmission': 'automatic', 'fuel_type': 'petrol', 'color': 'Чёрный', 'seats': 5, 'price_per_day': 48000,
             'description': 'Бизнес-седан с высоким уровнем комфорта.'},
            {'brand': 'Toyota', 'category': 'Economy', 'title': 'Toyota Corolla 2023', 'model': 'Corolla', 'year': 2023,
             'transmission': 'cvt', 'fuel_type': 'petrol', 'color': 'Красный', 'seats': 5, 'price_per_day': 22000,
             'description': 'Мировой бестселлер в классе компактных седанов.'},
            {'brand': 'Hyundai', 'category': 'SUV', 'title': 'Hyundai Tucson 2022', 'model': 'Tucson', 'year': 2022,
             'transmission': 'automatic', 'fuel_type': 'petrol', 'color': 'Зелёный', 'seats': 5, 'price_per_day': 32000,
             'description': 'Стильный кроссовер с богатой комплектацией.'},
        ]

        for d in cars_data:
            brand = Brand.objects.get(name=d['brand'])
            category = Category.objects.get(name=d['category'])
            car, created = Car.objects.get_or_create(
                title=d['title'],
                defaults={
                    'brand': brand,
                    'category': category,
                    'model': d['model'],
                    'year': d['year'],
                    'transmission': d['transmission'],
                    'fuel_type': d['fuel_type'],
                    'color': d['color'],
                    'seats': d['seats'],
                    'price_per_day': d['price_per_day'],
                    'description': d['description'],
                    'is_available': True,
                    'status': 'available',
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Добавлен: {car}'))
        self.stdout.write(self.style.SUCCESS('Готово. Запустите сервер: python manage.py runserver'))
