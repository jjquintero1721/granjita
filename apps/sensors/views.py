from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone

from apps.sensors.models import Sensor, SensorReading
from apps.sensors.serializers import SensorSerializer, SensorReadingSerializer
from apps.animals.serializers import SensorReadingInputSerializer

# Import patterns
from apps.animals.patterns.behavioral.observer import (
    SensorSubject, AlertSystemObserver,
    DataLoggerObserver, AutomaticResponseObserver
)
from apps.animals.patterns.structural.adapter import (
    LegacySensor, LegacySensorAdapter
)


class SensorViewSet(viewsets.ModelViewSet):
    """ViewSet para Sensores"""
    queryset = Sensor.objects.all()
    serializer_class = SensorSerializer

    @action(detail=True, methods=['post'])
    def add_reading(self, request, pk=None):
        """Agregar lectura de sensor (con soporte para legacy)"""
        sensor = self.get_object()
        serializer = SensorReadingInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        # Si es sensor legacy, usar Adapter
        if data.get('is_legacy') or sensor.is_legacy:
            # Simular sensor legacy
            legacy_sensor = LegacySensor(sensor.sensor_id, sensor.legacy_format or 'TEMP_OLD')
            adapter = LegacySensorAdapter(legacy_sensor)

            # Obtener lectura adaptada
            reading_data = adapter.get_reading()
            value = reading_data['value']
            raw_value = data.get('raw_data', reading_data.get('raw_value', ''))
        else:
            value = data['value']
            raw_value = ''

        # Configurar Observer Pattern
        sensor_subject = SensorSubject(sensor)

        # Adjuntar observadores
        alert_observer = AlertSystemObserver()
        logger_observer = DataLoggerObserver()
        auto_observer = AutomaticResponseObserver()

        sensor_subject.attach(alert_observer)
        sensor_subject.attach(logger_observer)
        sensor_subject.attach(auto_observer)

        # Crear lectura (esto dispara notificaciones si es necesario)
        reading = sensor_subject.set_reading(value)

        # Si había raw_value, actualizarlo
        if raw_value:
            reading.raw_value = raw_value
            reading.save()

        response_data = {
            'reading': SensorReadingSerializer(reading).data,
            'alerts': alert_observer.get_recent_alerts(),
            'automatic_actions': auto_observer.actions_taken,
            'is_legacy_adapted': data.get('is_legacy', False)
        }

        return Response(response_data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['get'])
    def readings(self, request, pk=None):
        """Obtener lecturas de un sensor"""
        sensor = self.get_object()
        limit = int(request.query_params.get('limit', 10))

        readings = sensor.readings.all()[:limit]
        serializer = SensorReadingSerializer(readings, many=True)

        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def alerts(self, request):
        """Obtener todas las alertas activas"""
        readings_with_alerts = SensorReading.objects.filter(is_alert=True).order_by('-timestamp')[:20]

        alerts = []
        for reading in readings_with_alerts:
            alerts.append({
                'sensor': reading.sensor.name,
                'sensor_type': reading.sensor.sensor_type,
                'value': float(reading.value),
                'unit': reading.sensor.unit,
                'message': reading.alert_message,
                'timestamp': reading.timestamp,
                'corral': reading.sensor.corral.name if reading.sensor.corral else None
            })

        return Response({
            'total_alerts': len(alerts),
            'alerts': alerts
        })

    @action(detail=False, methods=['post'])
    def simulate_readings(self, request):
        """Simular lecturas de múltiples sensores"""
        import random

        sensors = Sensor.objects.filter(status='ACTIVE')
        readings_created = []

        for sensor in sensors:
            # Generar valor según tipo de sensor
            if sensor.sensor_type == 'TEMP':
                value = random.uniform(15, 30)
            elif sensor.sensor_type == 'HUM':
                value = random.uniform(40, 80)
            elif sensor.sensor_type in ['FOOD', 'WATER']:
                value = random.uniform(0, 100)
            elif sensor.sensor_type == 'WEIGHT':
                value = random.uniform(100, 600)
            else:
                value = random.uniform(0, 100)

            reading = SensorReading.objects.create(
                sensor=sensor,
                value=value,
                timestamp=timezone.now()
            )
            reading.check_thresholds()

            readings_created.append({
                'sensor': sensor.name,
                'value': float(value),
                'unit': sensor.unit,
                'is_alert': reading.is_alert
            })

        return Response({
            'sensors_read': len(readings_created),
            'readings': readings_created
        })


class SensorReadingViewSet(viewsets.ModelViewSet):
    """ViewSet para Lecturas de Sensores"""
    queryset = SensorReading.objects.all()
    serializer_class = SensorReadingSerializer

    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Obtener lecturas recientes"""
        limit = int(request.query_params.get('limit', 20))
        readings = self.queryset[:limit]
        serializer = self.serializer_class(readings, many=True)
        return Response(serializer.data)