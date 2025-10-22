# apps/animals/models.py

from django.db import models
from django.contrib.auth.models import User
import json


class AnimalType(models.TextChoices):
    VACA = 'VACA', 'Vaca'
    CERDO = 'CERDO', 'Cerdo'
    GALLINA = 'GALLINA', 'Gallina'


class AnimalPurpose(models.TextChoices):
    LECHE = 'LECHE', 'Producción de Leche'
    CARNE = 'CARNE', 'Producción de Carne'
    HUEVOS = 'HUEVOS', 'Producción de Huevos'
    REPRODUCCION = 'REPRODUCCION', 'Reproducción'


class HealthState(models.TextChoices):
    SANO = 'SANO', 'Sano'
    ENFERMO = 'ENFERMO', 'Enfermo'
    EN_TRATAMIENTO = 'EN_TRATAMIENTO', 'En Tratamiento'
    CUARENTENA = 'CUARENTENA', 'En Cuarentena'


class Corral(models.Model):
    """Modelo para representar un corral en la granja"""
    name = models.CharField(max_length=100)
    animal_type = models.CharField(max_length=20, choices=AnimalType.choices)
    capacity = models.IntegerField(default=10)
    location = models.CharField(max_length=200)
    temperature = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    humidity = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    food_level = models.DecimalField(max_digits=5, decimal_places=2, default=100.0)  # Porcentaje
    water_level = models.DecimalField(max_digits=5, decimal_places=2, default=100.0)  # Porcentaje
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Corral'
        verbose_name_plural = 'Corrales'

    def __str__(self):
        return f"{self.name} - {self.get_animal_type_display()}"

    @property
    def current_animals_count(self):
        return self.animals.count()

    @property
    def is_full(self):
        return self.current_animals_count >= self.capacity


class Animal(models.Model):
    """Modelo base para todos los animales de la granja"""
    # Identificación
    tag_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100, null=True, blank=True)
    animal_type = models.CharField(max_length=20, choices=AnimalType.choices)
    breed = models.CharField(max_length=100)  # Raza

    # Propósito y ubicación
    purpose = models.CharField(max_length=20, choices=AnimalPurpose.choices)
    corral = models.ForeignKey(Corral, on_delete=models.SET_NULL, null=True, related_name='animals')

    # Características físicas
    weight = models.DecimalField(max_digits=8, decimal_places=2)  # kg
    height = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)  # cm
    age_months = models.IntegerField()  # Edad en meses
    birth_date = models.DateField(null=True, blank=True)

    # Estado de salud
    health_state = models.CharField(max_length=20, choices=HealthState.choices, default=HealthState.SANO)
    last_vaccination_date = models.DateField(null=True, blank=True)
    last_medical_check = models.DateField(null=True, blank=True)

    # Producción (puede ser null dependiendo del tipo de animal)
    daily_production = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)  # litros/huevos

    # Características adicionales (almacenadas como JSON para flexibilidad)
    additional_features = models.JSONField(default=dict, blank=True)

    # Tracking
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Animal'
        verbose_name_plural = 'Animales'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.tag_id} - {self.get_animal_type_display()} ({self.name or 'Sin nombre'})"

    def add_feature(self, feature_name, feature_value):
        """Método para agregar características adicionales dinámicamente"""
        self.additional_features[feature_name] = feature_value
        self.save()

    def get_feature(self, feature_name):
        """Obtener una característica adicional"""
        return self.additional_features.get(feature_name)


class VaccinationRecord(models.Model):
    """Registro de vacunación de animales"""
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name='vaccinations')
    vaccine_name = models.CharField(max_length=100)
    vaccination_date = models.DateField()
    next_vaccination_date = models.DateField(null=True, blank=True)
    veterinarian = models.CharField(max_length=100)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Registro de Vacunación'
        verbose_name_plural = 'Registros de Vacunación'
        ordering = ['-vaccination_date']

    def __str__(self):
        return f"Vacunación {self.vaccine_name} - {self.animal.tag_id}"


class MedicalRecord(models.Model):
    """Historial médico de animales"""
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name='medical_records')
    diagnosis = models.TextField()
    treatment = models.TextField()
    medication = models.CharField(max_length=200, blank=True)
    check_date = models.DateField()
    follow_up_date = models.DateField(null=True, blank=True)
    veterinarian = models.CharField(max_length=100)
    health_state_before = models.CharField(max_length=20, choices=HealthState.choices)
    health_state_after = models.CharField(max_length=20, choices=HealthState.choices)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Registro Médico'
        verbose_name_plural = 'Registros Médicos'
        ordering = ['-check_date']

    def __str__(self):
        return f"Registro médico {self.check_date} - {self.animal.tag_id}"


class ProductionRecord(models.Model):
    """Registro de producción diaria de animales"""
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name='production_records')
    date = models.DateField()
    quantity = models.DecimalField(max_digits=8, decimal_places=2)  # litros de leche, número de huevos, etc.
    quality = models.CharField(max_length=50, blank=True)  # Calidad del producto
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Registro de Producción'
        verbose_name_plural = 'Registros de Producción'
        ordering = ['-date']
        unique_together = ['animal', 'date']

    def __str__(self):
        return f"Producción {self.date} - {self.animal.tag_id}: {self.quantity}"