from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
    path('', views.booking_list, name='list'),
    path('create/<slug:car_slug>/', views.booking_create, name='create'),
    path('<int:pk>/cancel/', views.booking_cancel, name='cancel'),
]
