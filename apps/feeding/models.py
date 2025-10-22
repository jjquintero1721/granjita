from django.db import models
from apps.animals.models import Animal, Corral, AnimalType


class Season(models.TextChoices):
    VERANO = 'SUMMER', 'Verano'
    INVIERNO = 'WINTER', 'Invierno'
    PRIMAVERA = 'SPRING', 'Primavera'
    OTONO = 'FALL', 'Otoño'


class FeedingStrategy(models.TextChoices):
    NORMAL = 'NORMAL', 'Alimentación Normal'
    INTENSIVA = 'INTENSIVE', 'Alimentación Intensiva'
    AHORRO = 'SAVING', 'Modo Ahorro'
    ESPECIAL = 'SPECIAL', 'Alimentación Especial'


class FoodType(models.Model):
    """Tipos de alimento disponibles"""
    name = models.CharField(max_length=100)
    animal_type = models.CharField(max_length=20, choices=AnimalType.choices)
    protein_percentage = models.DecimalField(max_digits=5, decimal_places=2)
    cost_per_kg = models.DecimalField(max_digits=10, decimal_places=2)
    stock_kg = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    min_stock_alert = models.DecimalField(max_digits=10, decimal_places=2, default=100)

    # Propiedades nutricionales
    calories_per_kg = models.IntegerField(default=0)
    vitamins = models.JSONField(default=dict, blank=True)
    minerals = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Tipo de Alimento'
        verbose_name_plural = 'Tipos de Alimento'

    def __str__(self):
        return f"{self.name} - {self.get_animal_type_display()}"


class FeedingSchedule(models.Model):
    """Horarios de alimentación"""
    corral = models.ForeignKey(Corral, on_delete=models.CASCADE, related_name='feeding_schedules')
    food_type = models.ForeignKey(FoodType, on_delete=models.SET_NULL, null=True)

    # Configuración del horario
    time = models.TimeField()
    quantity_kg = models.DecimalField(max_digits=10, decimal_places=2)
    season = models.CharField(max_length=10, choices=Season.choices)
    strategy = models.CharField(max_length=10, choices=FeedingStrategy.choices, default=FeedingStrategy.NORMAL)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Horario de Alimentación'
        verbose_name_plural = 'Horarios de Alimentación'
        ordering = ['time']

    def __str__(self):
        return f"{self.corral.name} - {self.time} - {self.quantity_kg}kg"


class FeedingRecord(models.Model):
    """Registro de alimentación ejecutada"""
    schedule = models.ForeignKey(FeedingSchedule, on_delete=models.SET_NULL, null=True, blank=True)
    corral = models.ForeignKey(Corral, on_delete=models.CASCADE)
    food_type = models.ForeignKey(FoodType, on_delete=models.SET_NULL, null=True)

    executed_at = models.DateTimeField()
    quantity_dispensed = models.DecimalField(max_digits=10, decimal_places=2)

    # Para tracking de comandos
    command_id = models.CharField(max_length=100, blank=True)
    executed_by = models.CharField(max_length=100, default='SYSTEM')

    notes = models.TextField(blank=True)
    success = models.BooleanField(default=True)
    error_message = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Registro de Alimentación'
        verbose_name_plural = 'Registros de Alimentación'
        ordering = ['-executed_at']

    def __str__(self):
        return f"Alimentación {self.corral.name} - {self.executed_at}"