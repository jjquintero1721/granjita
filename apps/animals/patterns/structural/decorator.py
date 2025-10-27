from abc import ABC, abstractmethod
from apps.animals.models import Animal


class AnimalComponent(ABC):
    """Componente base para el patrón Decorator"""

    @abstractmethod
    def get_description(self):
        pass

    @abstractmethod
    def get_features(self):
        pass

    @abstractmethod
    def get_cost_multiplier(self):
        """Multiplicador de costo de mantenimiento"""
        pass


class BasicAnimal(AnimalComponent):
    """Animal básico sin características adicionales"""

    def __init__(self, animal):
        self.animal = animal

    def get_description(self):
        return f"{self.animal.get_animal_type_display()} - {self.animal.tag_id}"

    def get_features(self):
        return {
            'tag_id': self.animal.tag_id,
            'type': self.animal.animal_type,
            'breed': self.animal.breed,
            'weight': float(self.animal.weight),
            'age_months': self.animal.age_months
        }

    def get_cost_multiplier(self):
        return 1.0


class AnimalDecorator(AnimalComponent):
    """Decorator base para añadir características a los animales"""

    def __init__(self, animal_component):
        self._animal_component = animal_component

    def get_description(self):
        return self._animal_component.get_description()

    def get_features(self):
        return self._animal_component.get_features()

    def get_cost_multiplier(self):
        return self._animal_component.get_cost_multiplier()


class AnimalConVacuna(AnimalDecorator):
    """Decorator que añade información de vacunación"""

    def __init__(self, animal_component, vaccine_name, vaccination_date):
        super().__init__(animal_component)
        self.vaccine_name = vaccine_name
        self.vaccination_date = vaccination_date

    def get_description(self):
        return f"{self._animal_component.get_description()} [Vacunado: {self.vaccine_name}]"

    def get_features(self):
        features = self._animal_component.get_features()
        features['vaccinations'] = features.get('vaccinations', [])
        features['vaccinations'].append({
            'vaccine': self.vaccine_name,
            'date': str(self.vaccination_date)
        })
        features['is_vaccinated'] = True
        return features

    def get_cost_multiplier(self):
        # Animales vacunados tienen menor costo de mantenimiento (menos riesgo de enfermedad)
        return self._animal_component.get_cost_multiplier() * 0.95


class AnimalConGPS(AnimalDecorator):
    """Decorator que añade tracking GPS"""

    def __init__(self, animal_component, gps_device_id):
        super().__init__(animal_component)
        self.gps_device_id = gps_device_id
        self.last_location = None

    def get_description(self):
        return f"{self._animal_component.get_description()} [GPS: {self.gps_device_id}]"

    def get_features(self):
        features = self._animal_component.get_features()
        features['gps'] = {
            'device_id': self.gps_device_id,
            'tracking_enabled': True,
            'last_location': self.get_current_location()
        }
        return features

    def get_current_location(self):
        """Simula obtención de ubicación GPS"""
        import random
        return {
            'latitude': 4.7110 + random.uniform(-0.01, 0.01),  # Bogotá coordinates
            'longitude': -74.0721 + random.uniform(-0.01, 0.01),
            'timestamp': str(datetime.now())
        }

    def get_cost_multiplier(self):
        # GPS añade costo de mantenimiento por el dispositivo
        return self._animal_component.get_cost_multiplier() * 1.1


class AnimalConMonitoreoSalud(AnimalDecorator):
    """Decorator para monitoreo avanzado de salud"""

    def __init__(self, animal_component, sensor_id):
        super().__init__(animal_component)
        self.sensor_id = sensor_id

    def get_description(self):
        return f"{self._animal_component.get_description()} [Monitoreo Salud: {self.sensor_id}]"

    def get_features(self):
        features = self._animal_component.get_features()
        features['health_monitoring'] = {
            'sensor_id': self.sensor_id,
            'vital_signs': self.get_vital_signs(),
            'health_score': self.calculate_health_score()
        }
        return features

    def get_vital_signs(self):
        """Simula lectura de signos vitales"""
        import random
        return {
            'heart_rate': random.randint(60, 100),
            'temperature': round(random.uniform(38.0, 39.5), 1),
            'activity_level': random.choice(['low', 'medium', 'high'])
        }

    def calculate_health_score(self):
        """Calcula un score de salud basado en los signos vitales"""
        import random
        return random.randint(75, 100)

    def get_cost_multiplier(self):
        # Monitoreo de salud incrementa el costo pero puede prevenir enfermedades
        return self._animal_component.get_cost_multiplier() * 1.15


class AnimalReproductor(AnimalDecorator):
    """Decorator para animales reproductores con características especiales"""

    def __init__(self, animal_component, genetic_quality, offspring_count=0):
        super().__init__(animal_component)
        self.genetic_quality = genetic_quality  # A+, A, B, C
        self.offspring_count = offspring_count

    def get_description(self):
        return f"{self._animal_component.get_description()} [Reproductor {self.genetic_quality}]"

    def get_features(self):
        features = self._animal_component.get_features()
        features['breeding'] = {
            'is_breeder': True,
            'genetic_quality': self.genetic_quality,
            'offspring_count': self.offspring_count,
            'breeding_value': self.calculate_breeding_value()
        }
        return features

    def calculate_breeding_value(self):
        """Calcula el valor reproductivo del animal"""
        quality_values = {'A+': 1.5, 'A': 1.3, 'B': 1.1, 'C': 1.0}
        return quality_values.get(self.genetic_quality, 1.0)

    def get_cost_multiplier(self):
        # Reproductores de alta calidad tienen mayor costo de mantenimiento
        quality_costs = {'A+': 1.3, 'A': 1.2, 'B': 1.1, 'C': 1.05}
        return self._animal_component.get_cost_multiplier() * quality_costs.get(self.genetic_quality, 1.0)