from django.urls import path
from . import views

app_name = 'cars'

urlpatterns = [
    path('', views.car_list, name='list'),
    path('favorites/', views.favorite_list, name='favorites'),
    path('compare/', views.compare_view, name='compare'),
    path('<slug:slug>/favorite-toggle/', views.favorite_toggle, name='favorite_toggle'),
    path('<slug:slug>/compare-toggle/', views.compare_toggle, name='compare_toggle'),
    path('<slug:slug>/review/', views.review_create, name='review_create'),
    path('<slug:slug>/', views.car_detail, name='detail'),
]
