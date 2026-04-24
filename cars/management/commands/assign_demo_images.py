from pathlib import Path
import shutil

from django.conf import settings
from django.core.management.base import BaseCommand

from cars.models import Car


class Command(BaseCommand):
    help = "Назначает демо-изображения всем автомобилям"

    def handle(self, *args, **options):
        source_dir = Path(settings.BASE_DIR) / "static" / "img" / "cars"
        target_dir = Path(settings.MEDIA_ROOT) / "cars"
        target_dir.mkdir(parents=True, exist_ok=True)

        demo_sources = sorted(source_dir.glob("car_*.svg"))
        if not demo_sources:
            self.stdout.write(self.style.ERROR("Не найдены demo-файлы static/img/cars/car_*.svg"))
            return

        cars = Car.objects.order_by("id")
        if not cars.exists():
            self.stdout.write(self.style.WARNING("Автомобили не найдены."))
            return

        updated = 0
        for index, car in enumerate(cars):
            src = demo_sources[index % len(demo_sources)]
            dest_name = f"car_{car.id}.svg"
            dest_path = target_dir / dest_name
            shutil.copyfile(src, dest_path)

            car.image.name = f"cars/{dest_name}"
            car.save(update_fields=["image"])
            updated += 1

        self.stdout.write(self.style.SUCCESS(f"Готово. Фото назначено: {updated} авто."))
