from django import template

register = template.Library()

PLACEHOLDERS = [
    'img/cars/car_1.svg',
    'img/cars/car_2.svg',
    'img/cars/car_3.svg',
    'img/cars/car_4.svg',
    'img/cars/car_5.svg',
    'img/cars/car_6.svg',
]


@register.filter
def car_placeholder(pk):
    try:
        index = int(pk) % len(PLACEHOLDERS)
    except (TypeError, ValueError):
        index = 0
    return PLACEHOLDERS[index]
