from django.contrib import admin
from apps.sensors.models import Sensor, SensorReading


@admin.register(Sensor)
class SensorAdmin(admin.ModelAdmin):
    list_display = ['sensor_id', 'name', 'sensor_type', 'status', 'corral',
                    'min_threshold', 'max_threshold', 'unit', 'is_legacy']
    list_filter = ['sensor_type', 'status', 'is_legacy']
    search_fields = ['sensor_id', 'name', 'manufacturer', 'model']
    ordering = ['-created_at']

    fieldsets = (
        ('Información Básica', {
            'fields': ('sensor_id', 'name', 'sensor_type', 'corral', 'status')
        }),
        ('Configuración', {
            'fields': ('min_threshold', 'max_threshold', 'unit')
        }),
        ('Legacy', {
            'fields': ('is_legacy', 'legacy_format'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('manufacturer', 'model', 'installation_date', 'last_maintenance'),
            'classes': ('collapse',)
        }),
    )


@admin.register(SensorReading)
class SensorReadingAdmin(admin.ModelAdmin):
    list_display = ['sensor', 'value', 'timestamp', 'is_alert']
    list_filter = ['is_alert', 'timestamp', 'sensor__sensor_type']
    search_fields = ['sensor__sensor_id', 'sensor__name']
    date_hierarchy = 'timestamp'
    ordering = ['-timestamp']

    def get_queryset(self, request):
        # Optimizar queries
        return super().get_queryset(request).select_related('sensor')