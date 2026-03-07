from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Car, Brand, Category


def car_list(request):
    qs = Car.objects.select_related('brand', 'category').filter(is_available=True)
    query = request.GET.get('q', '').strip()
    if query:
        qs = qs.filter(
            Q(title__icontains=query) |
            Q(model__icontains=query) |
            Q(brand__name__icontains=query)
        )
    brand_slug = request.GET.get('brand')
    if brand_slug:
        qs = qs.filter(brand__slug=brand_slug)
    category_slug = request.GET.get('category')
    if category_slug:
        qs = qs.filter(category__slug=category_slug)
    transmission = request.GET.get('transmission')
    if transmission:
        qs = qs.filter(transmission=transmission)
    fuel_type = request.GET.get('fuel_type')
    if fuel_type:
        qs = qs.filter(fuel_type=fuel_type)
    year_min = request.GET.get('year_min')
    if year_min:
        try:
            qs = qs.filter(year__gte=int(year_min))
        except ValueError:
            pass
    year_max = request.GET.get('year_max')
    if year_max:
        try:
            qs = qs.filter(year__lte=int(year_max))
        except ValueError:
            pass
    price_min = request.GET.get('price_min')
    if price_min:
        try:
            qs = qs.filter(price_per_day__gte=int(price_min))
        except ValueError:
            pass
    price_max = request.GET.get('price_max')
    if price_max:
        try:
            qs = qs.filter(price_per_day__lte=int(price_max))
        except ValueError:
            pass
    paginator = Paginator(qs, 9)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    get_copy = request.GET.copy()
    if 'page' in get_copy:
        get_copy.pop('page')
    query_string = get_copy.urlencode()
    context = {
        'query_string': query_string,
        'page_obj': page_obj,
        'cars': page_obj,
        'brands': Brand.objects.all(),
        'categories': Category.objects.all(),
        'car_transmissions': Car.TRANSMISSION_CHOICES,
        'car_fuel_types': Car.FUEL_CHOICES,
        'filters': {
            'q': query,
            'brand': brand_slug,
            'category': category_slug,
            'transmission': transmission,
            'fuel_type': fuel_type,
            'year_min': year_min,
            'year_max': year_max,
            'price_min': price_min,
            'price_max': price_max,
        },
    }
    return render(request, 'cars/car_list.html', context)


def car_detail(request, slug):
    car = get_object_or_404(Car.objects.select_related('brand', 'category'), slug=slug)
    context = {'car': car}
    return render(request, 'cars/car_detail.html', context)
