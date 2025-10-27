from rest_framework import serializers
from apps.feeding.models import FoodType, FeedingSchedule, FeedingRecord


class FoodTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodType
        fields = '__all__'


class FeedingScheduleSerializer(serializers.ModelSerializer):
    corral_name = serializers.CharField(source='corral.name', read_only=True)
    food_type_name = serializers.CharField(source='food_type.name', read_only=True)

    class Meta:
        model = FeedingSchedule
        fields = '__all__'


class FeedingRecordSerializer(serializers.ModelSerializer):
    corral_name = serializers.CharField(source='corral.name', read_only=True)
    food_type_name = serializers.CharField(source='food_type.name', read_only=True)

    class Meta:
        model = FeedingRecord
        fields = '__all__'