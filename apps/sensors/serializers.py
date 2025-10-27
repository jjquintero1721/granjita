from rest_framework import serializers
from apps.sensors.models import Sensor, SensorReading


class SensorSerializer(serializers.ModelSerializer):
    corral_name = serializers.CharField(source='corral.name', read_only=True)

    class Meta:
        model = Sensor
        fields = '__all__'


class SensorReadingSerializer(serializers.ModelSerializer):
    sensor_name = serializers.CharField(source='sensor.name', read_only=True)

    class Meta:
        model = SensorReading
        fields = '__all__'