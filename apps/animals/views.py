# apps/animals/views.py

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from datetime import datetime

from apps.animals.models import (
    Animal, Corral, VaccinationRecord,
    MedicalRecord, ProductionRecord
)
from apps.animals.serializers import (
    AnimalSerializer, CorralSerializer, VaccinationRecordSerializer,
    MedicalRecordSerializer, ProductionRecordSerializer,
    CreateAnimalSerializer, DecoratorAnimalSerializer,
    FeedingStrategySerializer, CommandSerializer,
    HealthStateSerializer
)

# Import patterns
from apps.animals.patterns.creational.factory import AnimalFactoryProducer
from apps.animals.patterns.creational.abstract_factory import (
    DairyFarmFactory, MeatFarmFactory, EggFarmFactory
)
from apps.animals.patterns.creational.builder import AnimalBuilder, AnimalDirector
from apps.animals.patterns.creational.singleton import AlimentadorGlobal

from apps.animals.patterns.structural.decorator import (
    BasicAnimal, AnimalConVacuna, AnimalConGPS,
    AnimalConMonitoreoSalud, AnimalReproductor
)
from apps.animals.patterns.structural.facade import GranjaFacade

from apps.animals.patterns.behavioral.strategy import (
    FeedingContext, NormalFeedingStrategy, WinterFeedingStrategy,
    SummerFeedingStrategy, IntensiveFeedingStrategy, SavingFeedingStrategy
)
from apps.animals.patterns.behavioral.command import (
    CommandInvoker, DispensarAlimentoCommand,
    ActivarRiegoCommand, AjustarClimatizacionCommand, MacroCommand
)
from apps.animals.patterns.behavioral.state import AnimalHealthContext
from apps.feeding.serializers import FoodTypeSerializer


class CorralViewSet(viewsets.ModelViewSet):
    """ViewSet para Corrales"""
    queryset = Corral.objects.all()
    serializer_class = CorralSerializer

    @action(detail=True, methods=['post'])
    def feed(self, request, pk=None):
        """Alimentar un corral usando Singleton y Command Pattern"""
        corral = self.get_object()
        cantidad = request.data.get('cantidad_kg')

        # Usar Command Pattern
        invoker = CommandInvoker()
        command = DispensarAlimentoCommand(corral.id, cantidad)
        result = invoker.execute_command(command)

        return Response(result)

    @action(detail=True, methods=['get'])
    def feeding_plan(self, request, pk=None):
        """Obtener plan de alimentación usando Strategy Pattern"""
        corral = self.get_object()
        strategy_type = request.query_params.get('strategy', 'normal')

        # Seleccionar estrategia
        strategies = {
            'normal': NormalFeedingStrategy(),
            'winter': WinterFeedingStrategy(),
            'summer': SummerFeedingStrategy(),
            'intensive': IntensiveFeedingStrategy(),
            'saving': SavingFeedingStrategy()
        }

        context = FeedingContext(strategies.get(strategy_type, NormalFeedingStrategy()))

        # Parámetros adicionales
        kwargs = {}
        if 'temperature' in request.query_params:
            kwargs['temperature'] = float(request.query_params['temperature'])
        if 'days_to_market' in request.query_params:
            kwargs['days_to_market'] = int(request.query_params['days_to_market'])

        plan = context.calculate_feeding_plan(corral, **kwargs)
        return Response(plan)

    @action(detail=False, methods=['get'])
    def status(self, request):
        """Estado general usando Facade Pattern"""
        facade = GranjaFacade()
        status = facade.obtener_estado_general()
        return Response(status)


class AnimalViewSet(viewsets.ModelViewSet):
    """ViewSet para Animales con todos los patrones"""
    queryset = Animal.objects.all()
    serializer_class = AnimalSerializer

    @action(detail=False, methods=['post'])
    def create_with_pattern(self, request):
        """Crear animales usando Factory, Abstract Factory o Builder"""
        serializer = CreateAnimalSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        animal = None
        additional_info = {}

        # Abstract Factory
        if data.get('farm_type'):
            factory_map = {
                'DAIRY': DairyFarmFactory(),
                'MEAT': MeatFarmFactory(),
                'EGG': EggFarmFactory()
            }

            factory = factory_map.get(data['farm_type'])
            if factory:
                # Crear animal y alimento relacionado
                animal = factory.create_animal(
                    name=data.get('name'),
                    corral_id=data.get('corral_id')
                )
                food = factory.create_food()
                environment = factory.get_environment_settings()

                additional_info = {
                    'food_created': FoodTypeSerializer(food).data,
                    'environment_settings': environment
                }

        # Builder Pattern
        elif data.get('use_builder'):
            builder = AnimalBuilder()
            director = AnimalDirector(builder)

            if data.get('builder_type') == 'premium_dairy':
                tag_id = f"PREMIUM-{timezone.now().timestamp()}"
                animal = director.create_premium_dairy_cow(
                    tag_id,
                    Corral.objects.get(id=data['corral_id']) if data.get('corral_id') else None
                )
            elif data.get('builder_type') == 'meat_pig':
                tag_id = f"MEAT-{timezone.now().timestamp()}"
                animal = director.create_meat_pig(
                    tag_id,
                    Corral.objects.get(id=data['corral_id']) if data.get('corral_id') else None
                )
            else:
                # Builder manual
                builder.set_basic_info(
                    f"CUSTOM-{timezone.now().timestamp()}",
                    data['animal_type'],
                    data.get('name')
                )
                builder.set_breed_and_purpose(
                    data.get('breed', 'Mixed'),
                    'CARNE'
                )
                builder.set_physical_characteristics(
                    data.get('weight', 100),
                    data.get('age_months', 12)
                )
                builder.set_health_info('SANO')

                if data.get('corral_id'):
                    corral = Corral.objects.get(id=data['corral_id'])
                    builder.set_location(corral)

                animal = builder.build()

        # Factory Method simple
        else:
            factory = AnimalFactoryProducer.get_factory(data['animal_type'])
            kwargs = {
                'name': data.get('name'),
                'breed': data.get('breed'),
                'weight': data.get('weight'),
                'age_months': data.get('age_months')
            }

            if data.get('corral_id'):
                kwargs['corral_id'] = data['corral_id']

            animal = factory.create_animal(**kwargs)

        if animal:
            response_data = {
                'animal': AnimalSerializer(animal).data,
                'pattern_used': 'Abstract Factory' if data.get('farm_type') else
                'Builder' if data.get('use_builder') else 'Factory Method',
                **additional_info
            }
            return Response(response_data, status=status.HTTP_201_CREATED)

        return Response({'error': 'No se pudo crear el animal'},
                        status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def apply_decorator(self, request, pk=None):
        """Aplicar decoradores a un animal"""
        animal = self.get_object()
        serializer = DecoratorAnimalSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        # Crear componente base
        component = BasicAnimal(animal)

        # Aplicar decoradores solicitados
        for decorator_type in data.get('decorators', []):
            if decorator_type == 'vaccine' and data.get('vaccine_name'):
                component = AnimalConVacuna(
                    component,
                    data['vaccine_name'],
                    timezone.now().date()
                )

                # También crear registro real
                VaccinationRecord.objects.create(
                    animal=animal,
                    vaccine_name=data['vaccine_name'],
                    vaccination_date=timezone.now().date(),
                    veterinarian='API'
                )

            elif decorator_type == 'gps' and data.get('gps_device_id'):
                component = AnimalConGPS(component, data['gps_device_id'])
                animal.add_feature('gps_device_id', data['gps_device_id'])

            elif decorator_type == 'health_monitor' and data.get('sensor_id'):
                component = AnimalConMonitoreoSalud(component, data['sensor_id'])
                animal.add_feature('health_sensor_id', data['sensor_id'])

            elif decorator_type == 'breeder' and data.get('genetic_quality'):
                component = AnimalReproductor(component, data['genetic_quality'])
                animal.add_feature('genetic_quality', data['genetic_quality'])
                animal.add_feature('is_breeder', True)

        # Obtener información decorada
        result = {
            'description': component.get_description(),
            'features': component.get_features(),
            'cost_multiplier': component.get_cost_multiplier(),
            'animal': AnimalSerializer(animal).data
        }

        return Response(result)

    @action(detail=True, methods=['post'])
    def health_action(self, request, pk=None):
        """Ejecutar acciones de salud usando State Pattern"""
        animal = self.get_object()
        serializer = HealthStateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        context = AnimalHealthContext(animal)
        result = {}

        action_type = data['action']

        if action_type == 'feed':
            result = context.feed()
        elif action_type == 'vaccinate':
            result = context.vaccinate()
        elif action_type == 'check':
            result = context.check_health()
        elif action_type == 'transition' and data.get('new_state'):
            result = context.transition_to(data['new_state'])

        # Agregar información adicional
        result['production_estimate'] = context.get_production_estimate()
        result['feeding_requirements'] = context.get_feeding_requirements()
        result['current_state'] = animal.health_state

        return Response(result)

    @action(detail=False, methods=['get'])
    def singleton_status(self, request):
        """Obtener estado del Singleton AlimentadorGlobal"""
        alimentador = AlimentadorGlobal()
        estado = alimentador.obtener_estado()

        # Verificar que es realmente singleton
        alimentador2 = AlimentadorGlobal()
        estado['is_singleton'] = alimentador is alimentador2

        return Response(estado)


class PatternDemoViewSet(viewsets.ViewSet):
    """ViewSet para demostrar todos los patrones integrados"""

    @action(detail=False, methods=['post'])
    def integrated_flow(self, request):
        """
        Flujo integrado que usa múltiples patrones:
        1. Observer detecta nivel bajo de alimento
        2. Factory crea animales para el corral
        3. Strategy define plan de alimentación
        4. Command ejecuta la alimentación
        5. Facade coordina todo
        """
        corral_id = request.data.get('corral_id', 1)

        try:
            # Inicializar Facade
            facade = GranjaFacade()

            # Simular detección de sensor (Observer)
            from apps.sensors.models import Sensor, SensorType
            from apps.animals.patterns.behavioral.observer import (
                SensorSubject, AlertSystemObserver,
                DataLoggerObserver, AutomaticResponseObserver
            )

            # Crear o obtener sensor
            sensor, created = Sensor.objects.get_or_create(
                sensor_id=f"FOOD-{corral_id}",
                defaults={
                    'name': f'Sensor Alimento Corral {corral_id}',
                    'sensor_type': SensorType.NIVEL_ALIMENTO,
                    'corral_id': corral_id,
                    'min_threshold': 20.0,
                    'max_threshold': 100.0,
                    'unit': '%'
                }
            )

            # Configurar Observer
            sensor_subject = SensorSubject(sensor)
            alert_observer = AlertSystemObserver()
            logger_observer = DataLoggerObserver()
            auto_observer = AutomaticResponseObserver()

            sensor_subject.attach(alert_observer)
            sensor_subject.attach(logger_observer)
            sensor_subject.attach(auto_observer)

            # Simular lectura baja
            reading = sensor_subject.set_reading(15.0)  # Nivel bajo

            # Obtener corral
            corral = Corral.objects.get(id=corral_id)

            # Si no hay animales, crear algunos con Factory
            if corral.animals.count() == 0:
                factory = AnimalFactoryProducer.get_factory(corral.animal_type)
                for i in range(3):
                    factory.create_animal(corral=corral)

            # Determinar estrategia según temporada
            month = timezone.now().month
            if month in [12, 1, 2]:  # Invierno
                strategy = WinterFeedingStrategy()
            elif month in [6, 7, 8]:  # Verano
                strategy = SummerFeedingStrategy()
            else:
                strategy = NormalFeedingStrategy()

            # Calcular plan de alimentación
            feeding_context = FeedingContext(strategy)
            plan = feeding_context.calculate_feeding_plan(corral)

            # Ejecutar comando de alimentación
            invoker = CommandInvoker()
            feed_command = DispensarAlimentoCommand(
                corral_id,
                plan['amount_per_feeding_kg']
            )

            # Crear macro comando con múltiples acciones
            macro = MacroCommand()
            macro.add_command(feed_command)
            macro.add_command(ActivarRiegoCommand(corral_id, 10))
            macro.add_command(AjustarClimatizacionCommand(20, 60))

            # Ejecutar macro
            macro_result = invoker.execute_command(macro)

            # Obtener estado final con Facade
            final_status = facade.obtener_estado_general()

            # Preparar respuesta
            response = {
                'flow_completed': True,
                'patterns_used': [
                    'Observer (Sensor monitoring)',
                    'Factory Method (Animal creation)',
                    'Strategy (Feeding plan)',
                    'Command (Action execution)',
                    'Singleton (Global feeder)',
                    'Facade (System coordination)'
                ],
                'sensor_reading': {
                    'value': reading.value,
                    'is_alert': reading.is_alert,
                    'alert_message': reading.alert_message
                },
                'alerts_generated': alert_observer.get_recent_alerts(),
                'auto_actions': auto_observer.actions_taken,
                'feeding_plan': plan,
                'commands_executed': macro_result,
                'system_status': final_status
            }

            return Response(response)

        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=False, methods=['post'])
    def adapter_demo(self, request):
        """Demostración del Adapter Pattern con sensores legacy"""
        from apps.animals.patterns.structural.adapter import (
            LegacySensor, LegacySensorAdapter
        )

        sensor_type = request.data.get('sensor_type', 'TEMP_OLD')

        # Crear sensor legacy
        legacy_sensor = LegacySensor('LEGACY-001', sensor_type)

        # Crear adaptador
        adapter = LegacySensorAdapter(legacy_sensor)

        # Obtener lectura adaptada
        modern_reading = adapter.get_reading()
        status = adapter.get_sensor_status()

        # Comparar con datos crudos
        raw_data = legacy_sensor.read_raw_data()

        response = {
            'pattern': 'Adapter',
            'legacy_format': {
                'sensor_type': sensor_type,
                'raw_data': raw_data,
                'status_code': legacy_sensor.get_status_code()
            },
            'adapted_format': {
                'reading': modern_reading,
                'status': status
            },
            'description': 'El Adapter convierte datos de sensores legacy al formato moderno esperado'
        }

        return Response(response)

    @action(detail=False, methods=['get'])
    def command_history(self, request):
        """Ver historial de comandos y capacidad de undo/redo"""
        # Este sería persistente en una aplicación real
        invoker = CommandInvoker()

        # Ejecutar algunos comandos de ejemplo
        invoker.execute_command(DispensarAlimentoCommand(1, 50))
        invoker.execute_command(ActivarRiegoCommand(1, 15))
        invoker.execute_command(AjustarClimatizacionCommand(22, 65))

        history = invoker.get_history()

        # Demostrar undo
        undo_result = invoker.undo()

        # Demostrar redo
        redo_result = invoker.redo()

        response = {
            'pattern': 'Command',
            'history': history,
            'undo_demo': undo_result,
            'redo_demo': redo_result,
            'description': 'Command pattern permite ejecutar, deshacer y rehacer operaciones'
        }

        return Response(response)

    @action(detail=False, methods=['post'])
    def register_all_dispensers(self, request):
        """Registrar dispensadores en todos los corrales existentes"""
        from apps.animals.patterns.creational.singleton import AlimentadorGlobal

        alimentador = AlimentadorGlobal()
        corrales = Corral.objects.all()

        if corrales.count() == 0:
            return Response({
                'success': False,
                'message': 'No hay corrales en el sistema'
            }, status=status.HTTP_404_NOT_FOUND)

        registered = []
        for corral in corrales:
            result = alimentador.registrar_dispensador(
                corral.id,
                {
                    'modelo': 'AutoFeeder3000',
                    'capacidad': 500,
                    'estado': 'activo'
                }
            )
            registered.append({
                'corral_id': corral.id,
                'corral_name': corral.name,
                'result': result
            })

        return Response({
            'success': True,
            'pattern_used': 'Singleton Pattern',
            'total_registrados': len(registered),
            'corrales': registered,
            'estado_sistema': alimentador.obtener_estado()
        })

    @action(detail=True, methods=['post'])
    def register_dispenser(self, request, pk=None):
        """Registrar dispensador en un corral específico"""
        corral = self.get_object()

        from apps.animals.patterns.creational.singleton import AlimentadorGlobal

        alimentador = AlimentadorGlobal()
        result = alimentador.registrar_dispensador(
            corral.id,
            {
                'modelo': request.data.get('modelo', 'AutoFeeder3000'),
                'capacidad': request.data.get('capacidad', 500),
                'estado': 'activo'
            }
        )

        return Response({
            'success': True,
            'pattern_used': 'Singleton Pattern',
            'message': result,
            'corral': {
                'id': corral.id,
                'name': corral.name
            },
            'dispensador': {
                'modelo': request.data.get('modelo', 'AutoFeeder3000'),
                'capacidad': request.data.get('capacidad', 500)
            },
            'dispensadores_totales': len(alimentador.dispensadores)
        })