from rest_framework import serializers
from apps.animals.models import Animal, Corral, VaccinationRecord, MedicalRecord, ProductionRecord


class CorralSerializer(serializers.ModelSerializer):
    current_animals_count = serializers.ReadOnlyField()
    is_full = serializers.ReadOnlyField()

    class Meta:
        model = Corral
        fields = '__all__'


class AnimalSerializer(serializers.ModelSerializer):
    corral_name = serializers.CharField(source='corral.name', read_only=True)

    class Meta:
        model = Animal
        fields = '__all__'


class VaccinationRecordSerializer(serializers.ModelSerializer):
    animal_tag = serializers.CharField(source='animal.tag_id', read_only=True)

    class Meta:
        model = VaccinationRecord
        fields = '__all__'


class MedicalRecordSerializer(serializers.ModelSerializer):
    animal_tag = serializers.CharField(source='animal.tag_id', read_only=True)

    class Meta:
        model = MedicalRecord
        fields = '__all__'


class ProductionRecordSerializer(serializers.ModelSerializer):
    animal_tag = serializers.CharField(source='animal.tag_id', read_only=True)

    class Meta:
        model = ProductionRecord
        fields = '__all__'


# Serializers para patrones

class CreateAnimalSerializer(serializers.Serializer):
    """Serializer para crear animales usando Factory"""
    animal_type = serializers.ChoiceField(choices=['VACA', 'CERDO', 'GALLINA'])
    farm_type = serializers.ChoiceField(
        choices=['DAIRY', 'MEAT', 'EGG'],
        required=False,
        help_text="Usar Abstract Factory para crear familia completa"
    )
    name = serializers.CharField(required=False)
    breed = serializers.CharField(required=False)
    weight = serializers.DecimalField(max_digits=8, decimal_places=2, required=False)
    age_months = serializers.IntegerField(required=False)
    corral_id = serializers.IntegerField(required=False)
    use_builder = serializers.BooleanField(default=False, help_text="Usar Builder pattern")
    builder_type = serializers.ChoiceField(
        choices=['premium_dairy', 'meat_pig'],
        required=False
    )


class DecoratorAnimalSerializer(serializers.Serializer):
    """Serializer para aplicar decoradores a animales"""
    animal_id = serializers.IntegerField()
    decorators = serializers.ListField(
        child=serializers.ChoiceField(choices=['vaccine', 'gps', 'health_monitor', 'breeder'])
    )
    vaccine_name = serializers.CharField(required=False)
    gps_device_id = serializers.CharField(required=False)
    sensor_id = serializers.CharField(required=False)
    genetic_quality = serializers.ChoiceField(choices=['A+', 'A', 'B', 'C'], required=False)


class FeedingStrategySerializer(serializers.Serializer):
    """Serializer para estrategias de alimentación"""
    corral_id = serializers.IntegerField()
    strategy = serializers.ChoiceField(
        choices=['normal', 'winter', 'summer', 'intensive', 'saving']
    )
    temperature = serializers.DecimalField(max_digits=5, decimal_places=2, required=False)
    days_to_market = serializers.IntegerField(required=False)


class CommandSerializer(serializers.Serializer):
    """Serializer para ejecutar comandos"""
    command_type = serializers.ChoiceField(
        choices=['feed', 'water', 'climate', 'macro']
    )
    parameters = serializers.JSONField()


class SensorReadingInputSerializer(serializers.Serializer):
    """Serializer para lecturas de sensores"""
    sensor_id = serializers.IntegerField()
    value = serializers.DecimalField(max_digits=10, decimal_places=2)
    is_legacy = serializers.BooleanField(default=False)
    raw_data = serializers.CharField(required=False)


class HealthStateSerializer(serializers.Serializer):
    """Serializer para cambios de estado de salud"""
    animal_id = serializers.IntegerField()
    action = serializers.ChoiceField(choices=['feed', 'vaccinate', 'check', 'transition'])
    new_state = serializers.ChoiceField(
        choices=['SANO', 'ENFERMO', 'EN_TRATAMIENTO', 'CUARENTENA'],
        required=False
    )