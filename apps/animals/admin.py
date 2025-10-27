from django.contrib import admin
from apps.animals.models import (
    Animal, Corral, VaccinationRecord,
    MedicalRecord, ProductionRecord
)


@admin.register(Corral)
class CorralAdmin(admin.ModelAdmin):
    list_display = ['name', 'animal_type', 'capacity', 'current_animals_count',
                    'food_level', 'water_level', 'location']
    list_filter = ['animal_type', 'created_at']
    search_fields = ['name', 'location']
    ordering = ['-created_at']

    def current_animals_count(self, obj):
        return obj.current_animals_count

    current_animals_count.short_description = 'Animales Actuales'


@admin.register(Animal)
class AnimalAdmin(admin.ModelAdmin):
    list_display = ['tag_id', 'name', 'animal_type', 'breed', 'purpose',
                    'health_state', 'weight', 'age_months', 'corral']
    list_filter = ['animal_type', 'purpose', 'health_state', 'is_active']
    search_fields = ['tag_id', 'name', 'breed']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        ('Identificación', {
            'fields': ('tag_id', 'name', 'animal_type', 'breed', 'purpose')
        }),
        ('Ubicación', {
            'fields': ('corral',)
        }),
        ('Características Físicas', {
            'fields': ('weight', 'height', 'age_months', 'birth_date')
        }),
        ('Estado de Salud', {
            'fields': ('health_state', 'last_vaccination_date', 'last_medical_check')
        }),
        ('Producción', {
            'fields': ('daily_production',)
        }),
        ('Características Adicionales', {
            'fields': ('additional_features',),
            'classes': ('collapse',)
        }),
        ('Metadatos', {
            'fields': ('is_active', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(VaccinationRecord)
class VaccinationRecordAdmin(admin.ModelAdmin):
    list_display = ['animal', 'vaccine_name', 'vaccination_date',
                    'next_vaccination_date', 'veterinarian']
    list_filter = ['vaccination_date', 'vaccine_name']
    search_fields = ['animal__tag_id', 'vaccine_name', 'veterinarian']
    date_hierarchy = 'vaccination_date'


@admin.register(MedicalRecord)
class MedicalRecordAdmin(admin.ModelAdmin):
    list_display = ['animal', 'check_date', 'health_state_before',
                    'health_state_after', 'veterinarian']
    list_filter = ['check_date', 'health_state_before', 'health_state_after']
    search_fields = ['animal__tag_id', 'diagnosis', 'treatment', 'veterinarian']
    date_hierarchy = 'check_date'


@admin.register(ProductionRecord)
class ProductionRecordAdmin(admin.ModelAdmin):
    list_display = ['animal', 'date', 'quantity', 'quality']
    list_filter = ['date', 'quality']
    search_fields = ['animal__tag_id']
    date_hierarchy = 'date'