from django.contrib import admin
from .models import Brand, Car, Category, Favorite, Review


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ('title', 'brand', 'category', 'model', 'year', 'price_per_day', 'status', 'is_available', 'created_at')
    list_filter = ('brand', 'category', 'status', 'transmission', 'fuel_type', 'year')
    search_fields = ('title', 'model', 'brand__name')
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ('status', 'is_available')
    readonly_fields = ('created_at',)


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'car', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'car__title', 'car__model')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'car', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('user__username', 'car__title', 'car__model', 'text')
