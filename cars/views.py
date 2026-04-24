from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST

from .forms import ReviewForm
from .models import Brand, Car, Category, Favorite, Review


def _get_compare_slugs(request):
    return request.session.get('compare_cars', [])


def car_list(request):
    qs = Car.objects.select_related('brand', 'category').filter(is_available=True).annotate(avg_rating=Avg('reviews__rating'))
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
        'compare_slugs': _get_compare_slugs(request),
    }
    if request.user.is_authenticated:
        favorite_ids = Favorite.objects.filter(user=request.user, car__in=page_obj.object_list).values_list('car_id', flat=True)
        context['favorite_ids'] = set(favorite_ids)
    else:
        context['favorite_ids'] = set()
    return render(request, 'cars/car_list.html', context)


def car_detail(request, slug):
    car = get_object_or_404(Car.objects.select_related('brand', 'category'), slug=slug)
    reviews = car.reviews.select_related('user')[:5]
    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(user=request.user, car=car).exists()
    context = {
        'car': car,
        'reviews': reviews,
        'avg_rating': car.reviews.aggregate(avg=Avg('rating'))['avg'],
        'review_form': ReviewForm(),
        'is_favorite': is_favorite,
        'compare_slugs': _get_compare_slugs(request),
    }
    return render(request, 'cars/car_detail.html', context)


@login_required
@require_POST
def favorite_toggle(request, slug):
    car = get_object_or_404(Car, slug=slug)
    fav, created = Favorite.objects.get_or_create(user=request.user, car=car)
    if not created:
        fav.delete()
        messages.info(request, 'Авто удалено из избранного.')
    else:
        messages.success(request, 'Авто добавлено в избранное.')
    next_url = request.POST.get('next')
    if next_url and next_url.startswith('/'):
        return redirect(next_url)
    return redirect('cars:detail', slug=slug)


@login_required
def favorite_list(request):
    favorites = Favorite.objects.filter(user=request.user).select_related('car', 'car__brand', 'car__category')
    return render(request, 'cars/favorites.html', {'favorites': favorites})


@require_POST
def compare_toggle(request, slug):
    car = get_object_or_404(Car, slug=slug)
    compare_slugs = _get_compare_slugs(request)
    if slug in compare_slugs:
        compare_slugs.remove(slug)
        messages.info(request, f'{car.brand.name} {car.model} удален из сравнения.')
    else:
        if len(compare_slugs) >= 3:
            messages.warning(request, 'Можно сравнить максимум 3 автомобиля.')
        else:
            compare_slugs.append(slug)
            messages.success(request, f'{car.brand.name} {car.model} добавлен в сравнение.')
    request.session['compare_cars'] = compare_slugs
    next_url = request.POST.get('next')
    if next_url and next_url.startswith('/'):
        return redirect(next_url)
    return redirect('cars:list')


def compare_view(request):
    compare_slugs = _get_compare_slugs(request)
    cars = list(Car.objects.filter(slug__in=compare_slugs).select_related('brand', 'category').annotate(avg_rating=Avg('reviews__rating')))
    order_map = {slug: i for i, slug in enumerate(compare_slugs)}
    cars.sort(key=lambda item: order_map.get(item.slug, 99))
    return render(request, 'cars/compare.html', {'cars': cars})


@login_required
@require_POST
def review_create(request, slug):
    car = get_object_or_404(Car, slug=slug)
    form = ReviewForm(request.POST)
    if form.is_valid():
        Review.objects.update_or_create(
            user=request.user,
            car=car,
            defaults=form.cleaned_data,
        )
        messages.success(request, 'Отзыв сохранен.')
    else:
        messages.error(request, 'Не удалось сохранить отзыв. Проверьте форму.')
    return redirect('cars:detail', slug=slug)
