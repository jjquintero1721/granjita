from django.contrib import admin
from apps.feeding.models import FoodType, FeedingSchedule, FeedingRecord


@admin.register(FoodType)
class FoodTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'animal_type', 'protein_percentage',
                    'cost_per_kg', 'stock_kg', 'min_stock_alert']
    list_filter = ['animal_type']
    search_fields = ['name']
    ordering = ['name']

    fieldsets = (
        ('Información Básica', {
            'fields': ('name', 'animal_type')
        }),
        ('Composición', {
            'fields': ('protein_percentage', 'calories_per_kg', 'vitamins', 'minerals')
        }),
        ('Inventario y Costos', {
            'fields': ('cost_per_kg', 'stock_kg', 'min_stock_alert')
        }),
    )


@admin.register(FeedingSchedule)
class FeedingScheduleAdmin(admin.ModelAdmin):
    list_display = ['corral', 'time', 'quantity_kg', 'season',
                    'strategy', 'is_active']
    list_filter = ['season', 'strategy', 'is_active', 'time']
    search_fields = ['corral__name']
    ordering = ['time']


@admin.register(FeedingRecord)
class FeedingRecordAdmin(admin.ModelAdmin):
    list_display = ['corral', 'executed_at', 'quantity_dispensed',
                    'executed_by', 'success']
    list_filter = ['success', 'executed_at', 'executed_by']
    search_fields = ['corral__name', 'command_id']
    date_hierarchy = 'executed_at'
    ordering = ['-executed_at']