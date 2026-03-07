from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'car', 'start_date', 'end_date', 'total_price', 'status', 'created_at')
    list_filter = ('status', 'start_date', 'created_at')
    search_fields = ('user__username', 'car__title', 'car__model')
    readonly_fields = ('created_at',)
    list_editable = ('status',)
    date_hierarchy = 'start_date'
