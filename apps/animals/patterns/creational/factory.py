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