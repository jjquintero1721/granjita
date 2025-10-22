from django.db import models
from apps.animals.models import Corral


class SensorType(models.TextChoices):
    TEMPERATURA = 'TEMP', 'Sensor de Temperatura'
    HUMEDAD = 'HUM', 'Sensor de Humedad'
    NIVEL_ALIMENTO = 'FOOD', 'Sensor de Nivel de Alimento'
    NIVEL_AGUA = 'WATER', 'Sensor de Nivel de Agua'
    MOVIMIENTO = 'MOV', 'Sensor de Movimiento'
    PESO = 'WEIGHT', 'Sensor de Peso'
    SALUD = 'HEALTH', 'Sensor de Salud'


class SensorStatus(models.TextChoices):
    ACTIVO = 'ACTIVE', 'Activo'
    INACTIVO = 'INACTIVE', 'Inactivo'
    MANTENIMIENTO = 'MAINT', 'En Mantenimiento'
    ERROR = 'ERROR', 'Con Error'


class Sensor(models.Model):
    """Modelo para representar sensores en la granja"""
    sensor_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    sensor_type = models.CharField(max_length=10, choices=SensorType.choices)
    corral = models.ForeignKey(Corral, on_delete=models.CASCADE, related_name='sensors', null=True, blank=True)
    status = models.CharField(max_length=10, choices=SensorStatus.choices, default=SensorStatus.ACTIVO)

    # Configuración del sensor
    min_threshold = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    max_threshold = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    unit = models.CharField(max_length=20)  # °C, %, kg, etc.

    # Para sensores legacy (necesitan adaptador)
    is_legacy = models.BooleanField(default=False)
    legacy_format = models.CharField(max_length=50, blank=True)  # Formato de datos legacy

    # Metadata
    manufacturer = models.CharField(max_length=100, blank=True)
    model = models.CharField(max_length=100, blank=True)
    installation_date = models.DateField(null=True, blank=True)
    last_maintenance = models.DateField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Sensor'
        verbose_name_plural = 'Sensores'

    def __str__(self):
        return f"{self.sensor_id} - {self.name} ({self.get_sensor_type_display()})"


class SensorReading(models.Model):
    """Lecturas de los sensores"""
    sensor = models.ForeignKey(Sensor, on_delete=models.CASCADE, related_name='readings')
    value = models.DecimalField(max_digits=10, decimal_places=2)
    raw_value = models.CharField(max_length=255, blank=True)  # Para almacenar el valor crudo de sensores legacy
    timestamp = models.DateTimeField()

    # Alertas
    is_alert = models.BooleanField(default=False)
    alert_message = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Lectura de Sensor'
        verbose_name_plural = 'Lecturas de Sensores'
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.sensor.sensor_id} - {self.value}{self.sensor.unit} @ {self.timestamp}"

    def check_thresholds(self):
        """Verificar si la lectura está dentro de los umbrales"""
        if self.sensor.min_threshold and self.value < self.sensor.min_threshold:
            self.is_alert = True
            self.alert_message = f"Valor por debajo del umbral mínimo ({self.sensor.min_threshold})"
        elif self.sensor.max_threshold and self.value > self.sensor.max_threshold:
            self.is_alert = True
            self.alert_message = f"Valor por encima del umbral máximo ({self.sensor.max_threshold})"
        else:
            self.is_alert = False
            self.alert_message = ""
        self.save()