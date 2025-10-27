# apps/animals/management/commands/populate_db.py
# Crear carpetas: apps/animals/management/commands/ con archivos __init__.py vacíos

from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import random

from apps.animals.models import Corral, Animal, AnimalType, AnimalPurpose, HealthState
from apps.sensors.models import Sensor, SensorType
from apps.feeding.models import FoodType, FeedingSchedule, Season
from apps.animals.patterns.creational.factory import AnimalFactoryProducer
from apps.animals.patterns.creational.singleton import AlimentadorGlobal


class Command(BaseCommand):
    help = 'Poblar la base de datos con datos de prueba'

    def handle(self, *args, **options):
        self.stdout.write('Iniciando población de base de datos...')

        # Limpiar datos existentes (opcional)
        if input('¿Desea limpiar la base de datos primero? (s/n): ').lower() == 's':
            self.clear_database()

        # Crear datos
        self.create_corrals()
        self.create_food_types()
        self.create_animals()
        self.create_sensors()
        self.create_feeding_schedules()
        self.setup_singleton()

        self.stdout.write(self.style.SUCCESS('✅ Base de datos poblada exitosamente'))
        self.print_summary()

    def clear_database(self):
        """Limpiar todos los datos"""
        self.stdout.write('Limpiando base de datos...')
        Animal.objects.all().delete()
        Corral.objects.all().delete()
        Sensor.objects.all().delete()
        FoodType.objects.all().delete()
        FeedingSchedule.objects.all().delete()
        self.stdout.write(self.style.WARNING('Base de datos limpiada'))

    def create_corrals(self):
        """Crear corrales de prueba"""
        self.stdout.write('Creando corrales...')

        corrals_data = [
            # Corrales de vacas
            {'name': 'Corral Lechero A', 'animal_type': AnimalType.VACA, 'capacity': 20,
             'location': 'Sector Norte - Zona A', 'temperature': 18.0, 'humidity': 65.0},
            {'name': 'Corral Lechero B', 'animal_type': AnimalType.VACA, 'capacity': 25,
             'location': 'Sector Norte - Zona B', 'temperature': 19.0, 'humidity': 63.0},

            # Corrales de cerdos
            {'name': 'Corral Engorde 1', 'animal_type': AnimalType.CERDO, 'capacity': 50,
             'location': 'Sector Central - Nave 1', 'temperature': 22.0, 'humidity': 60.0},
            {'name': 'Corral Engorde 2', 'animal_type': AnimalType.CERDO, 'capacity': 50,
             'location': 'Sector Central - Nave 2', 'temperature': 21.0, 'humidity': 58.0},
            {'name': 'Corral Cría Cerdos', 'animal_type': AnimalType.CERDO, 'capacity': 30,
             'location': 'Sector Central - Maternidad', 'temperature': 24.0, 'humidity': 55.0},

            # Gallineros
            {'name': 'Gallinero Ponedoras 1', 'animal_type': AnimalType.GALLINA, 'capacity': 200,
             'location': 'Sector Sur - Galpón 1', 'temperature': 23.0, 'humidity': 50.0},
            {'name': 'Gallinero Ponedoras 2', 'animal_type': AnimalType.GALLINA, 'capacity': 200,
             'location': 'Sector Sur - Galpón 2', 'temperature': 22.5, 'humidity': 52.0},
            {'name': 'Gallinero Engorde', 'animal_type': AnimalType.GALLINA, 'capacity': 300,
             'location': 'Sector Sur - Galpón 3', 'temperature': 24.0, 'humidity': 48.0},
        ]

        for data in corrals_data:
            corral, created = Corral.objects.get_or_create(
                name=data['name'],
                defaults=data
            )
            if created:
                self.stdout.write(f'  ✓ Corral creado: {corral.name}')

    def create_food_types(self):
        """Crear tipos de alimento"""
        self.stdout.write('Creando tipos de alimento...')

        foods_data = [
            # Alimento para vacas
            {
                'name': 'Concentrado Lechero Premium',
                'animal_type': AnimalType.VACA,
                'protein_percentage': 18.0,
                'cost_per_kg': 1.8,
                'stock_kg': 5000,
                'calories_per_kg': 3200,
                'vitamins': {'A': 'high', 'D': 'high', 'E': 'medium'},
                'minerals': {'calcium': 'high', 'phosphorus': 'medium'}
            },
            {
                'name': 'Forraje Verde',
                'animal_type': AnimalType.VACA,
                'protein_percentage': 12.0,
                'cost_per_kg': 0.5,
                'stock_kg': 10000,
                'calories_per_kg': 2000
            },

            # Alimento para cerdos
            {
                'name': 'Concentrado Engorde Cerdos',
                'animal_type': AnimalType.CERDO,
                'protein_percentage': 16.0,
                'cost_per_kg': 1.2,
                'stock_kg': 3000,
                'calories_per_kg': 3500
            },
            {
                'name': 'Concentrado Inicio Cerdos',
                'animal_type': AnimalType.CERDO,
                'protein_percentage': 20.0,
                'cost_per_kg': 1.5,
                'stock_kg': 1500,
                'calories_per_kg': 3800
            },

            # Alimento para gallinas
            {
                'name': 'Alimento Ponedoras',
                'animal_type': AnimalType.GALLINA,
                'protein_percentage': 17.0,
                'cost_per_kg': 0.9,
                'stock_kg': 2000,
                'calories_per_kg': 2800,
                'minerals': {'calcium': 'very_high'}
            },
            {
                'name': 'Alimento Engorde Pollos',
                'animal_type': AnimalType.GALLINA,
                'protein_percentage': 22.0,
                'cost_per_kg': 1.1,
                'stock_kg': 1800,
                'calories_per_kg': 3100
            }
        ]

        for data in foods_data:
            food, created = FoodType.objects.get_or_create(
                name=data['name'],
                animal_type=data['animal_type'],
                defaults=data
            )
            if created:
                self.stdout.write(f'  ✓ Alimento creado: {food.name}')

    def create_animals(self):
        """Crear animales usando Factory Pattern"""
        self.stdout.write('Creando animales con Factory Pattern...')

        corrals = Corral.objects.all()

        for corral in corrals:
            factory = AnimalFactoryProducer.get_factory(corral.animal_type)

            # Determinar cantidad de animales a crear
            if corral.animal_type == AnimalType.GALLINA:
                num_animals = min(100, corral.capacity // 2)  # Muchas gallinas
            elif corral.animal_type == AnimalType.CERDO:
                num_animals = min(20, corral.capacity // 2)  # Varios cerdos
            else:
                num_animals = min(10, corral.capacity // 2)  # Pocas vacas

            for i in range(num_animals):
                # Variar propósito según el corral
                if 'Lechero' in corral.name:
                    purpose = AnimalPurpose.LECHE
                elif 'Engorde' in corral.name:
                    purpose = AnimalPurpose.CARNE
                elif 'Ponedoras' in corral.name:
                    purpose = AnimalPurpose.HUEVOS
                else:
                    purpose = AnimalPurpose.REPRODUCCION

                # Crear animal con variaciones
                animal = factory.create_animal(
                    corral=corral,
                    purpose=purpose,
                    weight=self._random_weight(corral.animal_type),
                    age_months=random.randint(6, 48),
                    health_state=random.choice([
                        HealthState.SANO, HealthState.SANO, HealthState.SANO,  # 75% sanos
                        HealthState.EN_TRATAMIENTO
                    ])
                )

                # Añadir producción si aplica
                if purpose == AnimalPurpose.LECHE:
                    animal.daily_production = random.uniform(20, 35)
                elif purpose == AnimalPurpose.HUEVOS:
                    animal.daily_production = random.uniform(0.8, 1.2)

                animal.save()

            self.stdout.write(f'  ✓ {num_animals} animales creados en {corral.name}')

    def create_sensors(self):
        """Crear sensores para cada corral"""
        self.stdout.write('Creando sensores...')

        corrals = Corral.objects.all()
        sensor_configs = [
            {'type': SensorType.TEMPERATURA, 'min': 10.0, 'max': 35.0, 'unit': '°C'},
            {'type': SensorType.HUMEDAD, 'min': 30.0, 'max': 80.0, 'unit': '%'},
            {'type': SensorType.NIVEL_ALIMENTO, 'min': 20.0, 'max': 100.0, 'unit': '%'},
            {'type': SensorType.NIVEL_AGUA, 'min': 20.0, 'max': 100.0, 'unit': '%'},
        ]

        for corral in corrals:
            for config in sensor_configs:
                sensor, created = Sensor.objects.get_or_create(
                    sensor_id=f"{config['type']}-{corral.id}",
                    defaults={
                        'name': f"Sensor {config['type']} - {corral.name}",
                        'sensor_type': config['type'],
                        'corral': corral,
                        'min_threshold': config['min'],
                        'max_threshold': config['max'],
                        'unit': config['unit'],
                        'is_legacy': random.choice([False, False, False, True])  # 25% legacy
                    }
                )
                if created:
                    self.stdout.write(f'  ✓ Sensor creado: {sensor.name}')

    def create_feeding_schedules(self):
        """Crear horarios de alimentación"""
        self.stdout.write('Creando horarios de alimentación...')

        corrals = Corral.objects.all()

        for corral in corrals:
            food_type = FoodType.objects.filter(animal_type=corral.animal_type).first()

            if food_type:
                # Horarios según tipo de animal
                if corral.animal_type == AnimalType.GALLINA:
                    times = ['07:00', '12:00', '17:00']
                    quantities = [30, 40, 30]
                elif corral.animal_type == AnimalType.CERDO:
                    times = ['08:00', '14:00', '19:00']
                    quantities = [40, 30, 40]
                else:  # VACA
                    times = ['06:00', '13:00', '18:00']
                    quantities = [80, 60, 80]

                for time, qty in zip(times, quantities):
                    hour, minute = map(int, time.split(':'))
                    schedule, created = FeedingSchedule.objects.get_or_create(
                        corral=corral,
                        time=timezone.now().replace(hour=hour, minute=minute, second=0).time(),
                        defaults={
                            'food_type': food_type,
                            'quantity_kg': qty,
                            'season': Season.VERANO,
                            'strategy': 'NORMAL'
                        }
                    )
                    if created:
                        self.stdout.write(f'  ✓ Horario creado: {corral.name} - {time}')

    def setup_singleton(self):
        """Configurar el Singleton AlimentadorGlobal"""
        self.stdout.write('Configurando Sistema Global de Alimentación (Singleton)...')

        alimentador = AlimentadorGlobal()

        # Registrar dispensadores para cada corral
        for corral in Corral.objects.all():
            alimentador.registrar_dispensador(
                corral.id,
                {
                    'modelo': 'AutoFeeder3000',
                    'capacidad': 500,
                    'estado': 'activo'
                }
            )

        self.stdout.write(f'  ✓ {len(alimentador.dispensadores)} dispensadores registrados')
        self.stdout.write(f'  ✓ Estado del sistema: {alimentador.estado_sistema}')

    def _random_weight(self, animal_type):
        """Generar peso aleatorio según tipo de animal"""
        if animal_type == AnimalType.VACA:
            return random.uniform(350, 650)
        elif animal_type == AnimalType.CERDO:
            return random.uniform(80, 250)
        else:  # GALLINA
            return random.uniform(1.5, 3.5)

    def print_summary(self):
        """Imprimir resumen de datos creados"""
        self.stdout.write('\n' + '=' * 50)
        self.stdout.write('RESUMEN DE DATOS CREADOS')
        self.stdout.write('=' * 50)
        self.stdout.write(f'Corrales: {Corral.objects.count()}')
        self.stdout.write(f'Animales: {Animal.objects.count()}')
        self.stdout.write(f'  - Vacas: {Animal.objects.filter(animal_type=AnimalType.VACA).count()}')
        self.stdout.write(f'  - Cerdos: {Animal.objects.filter(animal_type=AnimalType.CERDO).count()}')
        self.stdout.write(f'  - Gallinas: {Animal.objects.filter(animal_type=AnimalType.GALLINA).count()}')
        self.stdout.write(f'Sensores: {Sensor.objects.count()}')
        self.stdout.write(f'Tipos de Alimento: {FoodType.objects.count()}')
        self.stdout.write(f'Horarios de Alimentación: {FeedingSchedule.objects.count()}')
        self.stdout.write('=' * 50)