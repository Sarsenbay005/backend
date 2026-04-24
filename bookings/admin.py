from django.contrib import admin
from django.core.exceptions import ValidationError

from .models import Booking, PromoCode


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'car', 'start_date', 'end_date', 'total_price', 'discount_amount', 'final_price', 'status', 'created_at')
    list_filter = ('status', 'start_date', 'created_at')
    search_fields = ('user__username', 'car__title', 'car__model')
    readonly_fields = ('created_at', 'total_price')
    list_editable = ('status',)
    date_hierarchy = 'start_date'
    actions = ('mark_confirmed', 'mark_active', 'mark_cancelled', 'mark_completed', 'delete_history')

    @admin.action(description='Подтвердить выбранные брони')
    def mark_confirmed(self, request, queryset):
        updated = 0
        skipped = 0
        for booking in queryset:
            if booking.status in ('cancelled', 'completed'):
                skipped += 1
                continue
            booking.status = 'confirmed'
            try:
                booking.save(update_fields=['status'])
                booking.sync_car_status()
                updated += 1
            except ValidationError:
                skipped += 1
        self.message_user(request, f'Подтверждено: {updated}. Пропущено: {skipped}.')

    @admin.action(description='Перевести выбранные брони в статус "В аренде"')
    def mark_active(self, request, queryset):
        updated = 0
        skipped = 0
        for booking in queryset:
            if booking.status in ('cancelled', 'completed'):
                skipped += 1
                continue
            booking.status = 'active'
            try:
                booking.save(update_fields=['status'])
                booking.sync_car_status()
                updated += 1
            except ValidationError:
                skipped += 1
        self.message_user(request, f'Переведено в "В аренде": {updated}. Пропущено: {skipped}.')

    @admin.action(description='Отменить выбранные брони')
    def mark_cancelled(self, request, queryset):
        updated = 0
        skipped = 0
        for booking in queryset:
            if booking.status in ('cancelled', 'completed'):
                skipped += 1
                continue
            booking.status = 'cancelled'
            try:
                booking.save(update_fields=['status'])
                booking.sync_car_status()
                updated += 1
            except ValidationError:
                skipped += 1
        self.message_user(request, f'Отменено: {updated}. Пропущено: {skipped}.')

    @admin.action(description='Отметить выбранные как завершенные')
    def mark_completed(self, request, queryset):
        updated = 0
        skipped = 0
        for booking in queryset:
            if booking.status in ('cancelled', 'completed'):
                skipped += 1
                continue
            booking.status = 'completed'
            try:
                booking.save(update_fields=['status'])
                booking.sync_car_status()
                updated += 1
            except ValidationError:
                skipped += 1
        self.message_user(request, f'Завершено: {updated}. Пропущено: {skipped}.')

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        obj.sync_car_status()

    @admin.action(description='Удалить историю (завершенные и отмененные)')
    def delete_history(self, request, queryset):
        to_delete = queryset.filter(status__in=('completed', 'cancelled'))
        count = to_delete.count()
        to_delete.delete()
        self.message_user(request, f'Удалено записей истории: {count}')


@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ('code', 'discount_percent', 'is_active', 'valid_from', 'valid_to', 'created_at')
    list_filter = ('is_active', 'discount_percent')
    search_fields = ('code',)
