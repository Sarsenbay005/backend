from django.shortcuts import render
from cars.models import Car


def home(request):
    featured = Car.objects.filter(is_available=True).select_related('brand', 'category')[:6]
    return render(request, 'main/home.html', {'featured_cars': featured})


def about(request):
    return render(request, 'main/about.html')


def contacts(request):
    return render(request, 'main/contacts.html')
