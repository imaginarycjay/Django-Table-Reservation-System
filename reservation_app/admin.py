from django.contrib import admin
from .models import (
    Customer,
    TableCategory,
    Table,
    ReservationStatus,
    Reservation,
    Payment,
    AuditLog,
)


# Customize Django Admin Branding
admin.site.site_header = "Django Table Reservation System"
admin.site.site_title = "Django Table Reservation System"
admin.site.index_title = "Dashboard"


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('id', 'first_name', 'last_name', 'email', 'phone', 'created_at')
    search_fields = ('first_name', 'last_name', 'email', 'phone')
    ordering = ('last_name', 'first_name')


@admin.register(TableCategory)
class TableCategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description', 'created_at')
    search_fields = ('name',)


@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ('id', 'table_number', 'category', 'capacity', 'location', 'is_active')
    list_filter = ('category', 'is_active', 'location')
    search_fields = ('table_number', 'location')


@admin.register(ReservationStatus)
class ReservationStatusAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description', 'is_active')
    search_fields = ('name',)


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'table', 'reservation_date', 'start_time', 'end_time', 'guests', 'status')
    list_filter = ('status', 'reservation_date', 'table')
    search_fields = ('customer__first_name', 'customer__last_name', 'customer__email', 'table__table_number')


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'reservation', 'amount', 'payment_method', 'payment_status', 'paid_at', 'transaction_ref')
    list_filter = ('payment_status', 'payment_method')
    search_fields = ('transaction_ref', 'reservation__customer__first_name', 'reservation__customer__last_name')


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'reservation', 'action', 'performed_by', 'action_time')
    list_filter = ('action', 'action_time')
    search_fields = ('action', 'performed_by', 'details')
    readonly_fields = ('action_time',)
