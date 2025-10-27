from apps.animals.models import AnimalType, AnimalPurpose, Animal


class AnimalBuilder:
    """Builder Pattern - Construye objetos Animal paso a paso"""

    def __init__(self):
        self.reset()

    def reset(self):
        self._animal_data = {}
        return self

    def set_basic_info(self, tag_id, animal_type, name=None):
        self._animal_data['tag_id'] = tag_id
        self._animal_data['animal_type'] = animal_type
        if name:
            self._animal_data['name'] = name
        return self

    def set_breed_and_purpose(self, breed, purpose):
        self._animal_data['breed'] = breed
        self._animal_data['purpose'] = purpose
        return self

    def set_physical_characteristics(self, weight, age_months, height=None):
        self._animal_data['weight'] = weight
        self._animal_data['age_months'] = age_months
        if height:
            self._animal_data['height'] = height
        return self

    def set_health_info(self, health_state, last_vaccination_date=None):
        self._animal_data['health_state'] = health_state
        if last_vaccination_date:
            self._animal_data['last_vaccination_date'] = last_vaccination_date
        return self

    def set_production(self, daily_production):
        self._animal_data['daily_production'] = daily_production
        return self

    def set_location(self, corral):
        self._animal_data['corral'] = corral
        return self

    def add_feature(self, feature_name, feature_value):
        if 'additional_features' not in self._animal_data:
            self._animal_data['additional_features'] = {}
        self._animal_data['additional_features'][feature_name] = feature_value
        return self

    def build(self):
        """Construir y guardar el animal en la base de datos"""
        if not all(
                k in self._animal_data for k in ['tag_id', 'animal_type', 'breed', 'purpose', 'weight', 'age_months']):
            raise ValueError("Faltan datos esenciales para crear el animal")

        animal = Animal.objects.create(**self._animal_data)
        self.reset()  # Reset para poder construir otro animal
        return animal


class AnimalDirector:
    """Director para el Builder - Define secuencias de construcción comunes"""

    def __init__(self, builder):
        self.builder = builder

    def create_premium_dairy_cow(self, tag_id, corral=None):
        """Crear una vaca lechera premium con todas las características"""
        return (self.builder
                .reset()
                .set_basic_info(tag_id, AnimalType.VACA, "Premium Holstein")
                .set_breed_and_purpose('Holstein', AnimalPurpose.LECHE)
                .set_physical_characteristics(550, 36, 140)
                .set_health_info('SANO')
                .set_production(35.0)
                .set_location(corral)
                .add_feature('genetic_quality', 'A+')
                .add_feature('lactation_number', 2)
                .build())

    def create_meat_pig(self, tag_id, corral=None):
        """Crear un cerdo de engorde"""
        return (self.builder
                .reset()
                .set_basic_info(tag_id, AnimalType.CERDO)
                .set_breed_and_purpose('Duroc', AnimalPurpose.CARNE)
                .set_physical_characteristics(200, 8)
                .set_health_info('SANO')
                .set_location(corral)
                .add_feature('feed_conversion_ratio', 2.8)
                .build())