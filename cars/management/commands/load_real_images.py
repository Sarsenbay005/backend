from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand

from cars.models import Car
import shutil


class Command(BaseCommand):
    help = "Назначает реальные фото из static/img/real_cars в поле image"

    def handle(self, *args, **options):
        cars = Car.objects.order_by("id")
        if not cars.exists():
            self.stdout.write(self.style.WARNING("Автомобили не найдены."))
            return

        source_dir = Path(settings.BASE_DIR) / "static" / "img" / "real_cars"
        source_images = sorted(source_dir.glob("*.jpg")) + sorted(source_dir.glob("*.jpeg")) + sorted(source_dir.glob("*.png"))
        if not source_images:
            self.stdout.write(
                self.style.ERROR(
                    "Папка с реальными фото пуста. Положи изображения в static/img/real_cars/"
                )
            )
            return

        target_dir = Path(settings.MEDIA_ROOT) / "cars"
        target_dir.mkdir(parents=True, exist_ok=True)

        updated = 0

        for index, car in enumerate(cars):
            src = source_images[index % len(source_images)]
            ext = src.suffix.lower() or ".jpg"
            file_name = f"real_car_{car.id}{ext}"
            file_path = target_dir / file_name

            shutil.copyfile(src, file_path)
            car.image.name = f"cars/{file_name}"
            car.save(update_fields=["image"])
            updated += 1

        self.stdout.write(self.style.SUCCESS(f"Готово. Назначено реальных фото: {updated}."))
