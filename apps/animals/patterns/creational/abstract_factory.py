from abc import ABC, abstractmethod
from apps.animals.models import Animal, AnimalType, AnimalPurpose
import random
import string


class AnimalFactory(ABC):
    """Factory Method Pattern - Clase abstracta para crear animales"""

    @abstractmethod
    def create_animal(self, **kwargs):
        pass

    def generate_tag_id(self, prefix):
        """Generar un ID único para el animal"""
        random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        return f"{prefix}-{random_suffix}"


class VacaFactory(AnimalFactory):
    """Factory concreto para crear vacas"""

    def create_animal(self, **kwargs):
        tag_id = kwargs.get('tag_id', self.generate_tag_id('VAC'))

        animal_data = {
            'tag_id': tag_id,
            'animal_type': AnimalType.VACA,
            'breed': kwargs.get('breed', 'Holstein'),
            'purpose': kwargs.get('purpose', AnimalPurpose.LECHE),
            'weight': kwargs.get('weight', 450.0),
            'age_months': kwargs.get('age_months', 24),
            'daily_production': kwargs.get('daily_production', 25.0),  # litros de leche
        }

        # Actualizar con cualquier parámetro adicional
        animal_data.update(kwargs)

        return Animal.objects.create(**animal_data)


class CerdoFactory(AnimalFactory):
    """Factory concreto para crear cerdos"""

    def create_animal(self, **kwargs):
        tag_id = kwargs.get('tag_id', self.generate_tag_id('CER'))

        animal_data = {
            'tag_id': tag_id,
            'animal_type': AnimalType.CERDO,
            'breed': kwargs.get('breed', 'Yorkshire'),
            'purpose': kwargs.get('purpose', AnimalPurpose.CARNE),
            'weight': kwargs.get('weight', 150.0),
            'age_months': kwargs.get('age_months', 12),
        }

        animal_data.update(kwargs)

        return Animal.objects.create(**animal_data)


class GallinaFactory(AnimalFactory):
    """Factory concreto para crear gallinas"""

    def create_animal(self, **kwargs):
        tag_id = kwargs.get('tag_id', self.generate_tag_id('GAL'))

        animal_data = {
            'tag_id': tag_id,
            'animal_type': AnimalType.GALLINA,
            'breed': kwargs.get('breed', 'Leghorn'),
            'purpose': kwargs.get('purpose', AnimalPurpose.HUEVOS),
            'weight': kwargs.get('weight', 2.5),
            'age_months': kwargs.get('age_months', 6),
            'daily_production': kwargs.get('daily_production', 1.0),  # huevos por día
        }

        animal_data.update(kwargs)

        return Animal.objects.create(**animal_data)


class AnimalFactoryProducer:
    """Factory producer - Punto de entrada para crear fábricas específicas"""

    @staticmethod
    def get_factory(animal_type):
        factories = {
            AnimalType.VACA: VacaFactory(),
            AnimalType.CERDO: CerdoFactory(),
            AnimalType.GALLINA: GallinaFactory(),
        }

        factory = factories.get(animal_type)
        if not factory:
            raise ValueError(f"No hay factory disponible para el tipo: {animal_type}")

        return factory


# apps/animals/patterns/creational/abstract_factory.py

from abc import ABC, abstractmethod
from apps.animals.models import Animal, AnimalType, AnimalPurpose
from apps.feeding.models import FoodType


class FarmAbstractFactory(ABC):
    """Abstract Factory Pattern - Define familias de objetos relacionados"""

    @abstractmethod
    def create_animal(self, **kwargs):
        pass

    @abstractmethod
    def create_food(self):
        pass

    @abstractmethod
    def get_environment_settings(self):
        pass


class DairyFarmFactory(FarmAbstractFactory):
    """Fábrica para granjas lecheras - crea vacas Holstein y alimento especializado"""

    def create_animal(self, **kwargs):
        from .factory import VacaFactory
        factory = VacaFactory()

        dairy_cow_data = {
            'breed': 'Holstein',
            'purpose': AnimalPurpose.LECHE,
            'daily_production': 30.0,
            **kwargs
        }

        return factory.create_animal(**dairy_cow_data)

    def create_food(self):
        food, created = FoodType.objects.get_or_create(
            name='Alimento Balanceado Lechero Premium',
            animal_type=AnimalType.VACA,
            defaults={
                'protein_percentage': 18.5,
                'cost_per_kg': 1.5,
                'calories_per_kg': 3200,
                'vitamins': {'A': 'high', 'D': 'high', 'E': 'medium'},
                'minerals': {'calcium': 'high', 'phosphorus': 'medium'},
                'stock_kg': 1000.0
            }
        )
        return food

    def get_environment_settings(self):
        return {
            'optimal_temperature': 15.0,  # °C
            'optimal_humidity': 65.0,  # %
            'lighting_hours': 16,
            'ventilation_rate': 'high',
            'space_per_animal': 9.0  # m²
        }


class MeatFarmFactory(FarmAbstractFactory):
    """Fábrica para granjas de carne - crea cerdos y alimento de engorde"""

    def create_animal(self, **kwargs):
        from .factory import CerdoFactory
        factory = CerdoFactory()

        meat_pig_data = {
            'breed': 'Duroc',
            'purpose': AnimalPurpose.CARNE,
            'weight': 180.0,
            **kwargs
        }

        return factory.create_animal(**meat_pig_data)

    def create_food(self):
        food, created = FoodType.objects.get_or_create(
            name='Alimento de Engorde Intensivo',
            animal_type=AnimalType.CERDO,
            defaults={
                'protein_percentage': 16.0,
                'cost_per_kg': 1.2,
                'calories_per_kg': 3500,
                'vitamins': {'B12': 'high', 'B6': 'medium'},
                'minerals': {'iron': 'high', 'zinc': 'medium'},
                'stock_kg': 800.0
            }
        )
        return food

    def get_environment_settings(self):
        return {
            'optimal_temperature': 20.0,
            'optimal_humidity': 60.0,
            'lighting_hours': 12,
            'ventilation_rate': 'medium',
            'space_per_animal': 2.5
        }


class EggFarmFactory(FarmAbstractFactory):
    """Fábrica para granjas de huevos - crea gallinas ponedoras"""

    def create_animal(self, **kwargs):
        from .factory import GallinaFactory
        factory = GallinaFactory()

        layer_hen_data = {
            'breed': 'ISA Brown',
            'purpose': AnimalPurpose.HUEVOS,
            'daily_production': 1.2,
            **kwargs
        }

        return factory.create_animal(**layer_hen_data)

    def create_food(self):
        food, created = FoodType.objects.get_or_create(
            name='Alimento para Ponedoras',
            animal_type=AnimalType.GALLINA,
            defaults={
                'protein_percentage': 17.0,
                'cost_per_kg': 0.8,
                'calories_per_kg': 2800,
                'vitamins': {'D3': 'high', 'A': 'medium'},
                'minerals': {'calcium': 'very_high', 'phosphorus': 'high'},
                'stock_kg': 500.0
            }
        )
        return food

    def get_environment_settings(self):
        return {
            'optimal_temperature': 22.0,
            'optimal_humidity': 55.0,
            'lighting_hours': 14,
            'ventilation_rate': 'high',
            'space_per_animal': 0.15
        }