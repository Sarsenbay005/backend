from django.core.management.base import BaseCommand

from bookings.models import PromoCode


class Command(BaseCommand):
    help = 'Создает демо-промокоды для презентации'

    def handle(self, *args, **options):
        promo_data = [
            ('STUDENT10', 10),
            ('MANAGER15', 15),
        ]
        created_count = 0
        for code, discount in promo_data:
            _, created = PromoCode.objects.update_or_create(
                code=code,
                defaults={'discount_percent': discount, 'is_active': True},
            )
            if created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(f'Промокоды готовы. Новых: {created_count}.'))
