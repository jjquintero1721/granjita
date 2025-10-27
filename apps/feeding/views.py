from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Sum

from apps.feeding.models import FoodType, FeedingSchedule, FeedingRecord, Season
from apps.feeding.serializers import (
    FoodTypeSerializer, FeedingScheduleSerializer, FeedingRecordSerializer
)
from apps.animals.models import Corral

# Import patterns
from apps.animals.patterns.behavioral.strategy import (
    FeedingContext, NormalFeedingStrategy, WinterFeedingStrategy,
    SummerFeedingStrategy, IntensiveFeedingStrategy, SavingFeedingStrategy
)
from apps.animals.patterns.behavioral.command import (
    CommandInvoker, DispensarAlimentoCommand, MacroCommand
)
from apps.animals.patterns.creational.singleton import AlimentadorGlobal
from apps.animals.patterns.structural.facade import GranjaFacade


class FoodTypeViewSet(viewsets.ModelViewSet):
    """ViewSet para Tipos de Alimento"""
    queryset = FoodType.objects.all()
    serializer_class = FoodTypeSerializer

    @action(detail=False, methods=['get'])
    def low_stock(self, request):
        """Obtener alimentos con stock bajo"""
        foods = FoodType.objects.filter(stock_kg__lt=models.F('min_stock_alert'))
        serializer = self.serializer_class(foods, many=True)

        return Response({
            'count': foods.count(),
            'foods': serializer.data
        })

    @action(detail=True, methods=['post'])
    def restock(self, request, pk=None):
        """Reabastecer alimento"""
        food = self.get_object()
        quantity = request.data.get('quantity_kg', 100)

        food.stock_kg += quantity
        food.save()

        return Response({
            'food': food.name,
            'new_stock': float(food.stock_kg),
            'added': quantity
        })


class FeedingScheduleViewSet(viewsets.ModelViewSet):
    """ViewSet para Horarios de Alimentación"""
    queryset = FeedingSchedule.objects.all()
    serializer_class = FeedingScheduleSerializer

    @action(detail=False, methods=['post'])
    def create_with_strategy(self, request):
        """Crear horarios usando Strategy Pattern"""
        corral_id = request.data.get('corral_id')
        strategy_type = request.data.get('strategy', 'normal')
        season = request.data.get('season', 'SUMMER')

        try:
            corral = Corral.objects.get(id=corral_id)

            # Seleccionar estrategia
            strategies = {
                'normal': NormalFeedingStrategy(),
                'winter': WinterFeedingStrategy(),
                'summer': SummerFeedingStrategy(),
                'intensive': IntensiveFeedingStrategy(),
                'saving': SavingFeedingStrategy()
            }

            strategy = strategies.get(strategy_type, NormalFeedingStrategy())
            context = FeedingContext(strategy)

            # Calcular plan
            plan = context.calculate_feeding_plan(corral)

            # Obtener tipo de alimento apropiado
            food_type = FoodType.objects.filter(animal_type=corral.animal_type).first()

            # Crear horarios
            schedules_created = []
            for time_str in plan['feeding_times']:
                hour, minute = map(int, time_str.split(':'))
                schedule = FeedingSchedule.objects.create(
                    corral=corral,
                    food_type=food_type,
                    time=timezone.now().replace(hour=hour, minute=minute).time(),
                    quantity_kg=plan['amount_per_feeding_kg'],
                    season=season,
                    strategy=strategy_type.upper()
                )
                schedules_created.append(schedule)

            return Response({
                'schedules_created': len(schedules_created),
                'plan': plan,
                'schedules': FeedingScheduleSerializer(schedules_created, many=True).data
            })

        except Corral.DoesNotExist:
            return Response(
                {'error': 'Corral no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=False, methods=['post'])
    def execute_now(self, request):
        """Ejecutar alimentación ahora usando Command Pattern"""
        schedule_id = request.data.get('schedule_id')

        if schedule_id:
            try:
                schedule = FeedingSchedule.objects.get(id=schedule_id)

                # Crear y ejecutar comando
                invoker = CommandInvoker()
                command = DispensarAlimentoCommand(
                    schedule.corral.id,
                    float(schedule.quantity_kg)
                )
                result = invoker.execute_command(command)

                # Actualizar stock de alimento
                if result['success'] and schedule.food_type:
                    schedule.food_type.stock_kg -= schedule.quantity_kg
                    schedule.food_type.save()

                return Response(result)

            except FeedingSchedule.DoesNotExist:
                return Response(
                    {'error': 'Horario no encontrado'},
                    status=status.HTTP_404_NOT_FOUND
                )

        # Ejecutar todos los horarios actuales
        current_time = timezone.now().time()
        schedules = FeedingSchedule.objects.filter(
            is_active=True,
            time__hour=current_time.hour,
            time__minute__range=(current_time.minute - 5, current_time.minute + 5)
        )

        invoker = CommandInvoker()
        macro = MacroCommand()

        for schedule in schedules:
            command = DispensarAlimentoCommand(
                schedule.corral.id,
                float(schedule.quantity_kg)
            )
            macro.add_command(command)

        if macro.commands:
            result = invoker.execute_command(macro)
            return Response(result)

        return Response({
            'message': 'No hay horarios para ejecutar en este momento'
        })


class FeedingRecordViewSet(viewsets.ModelViewSet):
    """ViewSet para Registros de Alimentación"""
    queryset = FeedingRecord.objects.all()
    serializer_class = FeedingRecordSerializer

    @action(detail=False, methods=['get'])
    def daily_summary(self, request):
        """Resumen diario usando Singleton y Facade"""
        date = request.query_params.get('date', timezone.now().date())

        # Usar Singleton para obtener estado global
        alimentador = AlimentadorGlobal()
        estado_global = alimentador.obtener_estado()

        # Usar Facade para resumen general
        facade = GranjaFacade()
        reporte = facade.generar_reporte_diario()

        # Obtener registros del día
        records = FeedingRecord.objects.filter(
            executed_at__date=date
        )

        total_dispensed = records.aggregate(
            total=Sum('quantity_dispensed')
        )['total'] or 0

        # Registros por corral
        by_corral = {}
        for record in records:
            corral_name = record.corral.name
            if corral_name not in by_corral:
                by_corral[corral_name] = {
                    'total_kg': 0,
                    'feeding_count': 0,
                    'success_rate': 0
                }

            by_corral[corral_name]['total_kg'] += float(record.quantity_dispensed)
            by_corral[corral_name]['feeding_count'] += 1
            if record.success:
                by_corral[corral_name]['success_rate'] += 1

        # Calcular tasas de éxito
        for corral in by_corral.values():
            if corral['feeding_count'] > 0:
                corral['success_rate'] = (corral['success_rate'] / corral['feeding_count']) * 100

        return Response({
            'date': date,
            'total_dispensed_kg': float(total_dispensed),
            'feeding_records': records.count(),
            'by_corral': by_corral,
            'global_feeder_status': estado_global,
            'farm_report': reporte
        })

    @action(detail=False, methods=['get'])
    def efficiency_report(self, request):
        """Reporte de eficiencia del sistema de alimentación"""
        days = int(request.query_params.get('days', 7))
        end_date = timezone.now().date()
        start_date = end_date - timezone.timedelta(days=days)

        records = FeedingRecord.objects.filter(
            executed_at__date__range=[start_date, end_date]
        )

        # Métricas de eficiencia
        total_records = records.count()
        successful_records = records.filter(success=True).count()
        total_dispensed = records.aggregate(Sum('quantity_dispensed'))['total'] or 0

        # Errores
        errors = records.filter(success=False).values_list('error_message', flat=True)
        error_summary = {}
        for error in errors:
            if error:
                error_summary[error] = error_summary.get(error, 0) + 1

        efficiency = {
            'period_days': days,
            'total_feedings': total_records,
            'successful_feedings': successful_records,
            'success_rate': (successful_records / total_records * 100) if total_records > 0 else 0,
            'total_food_dispensed_kg': float(total_dispensed),
            'average_per_day_kg': float(total_dispensed) / days if days > 0 else 0,
            'error_summary': error_summary,
            'patterns_utilized': [
                'Singleton (Global Feeder)',
                'Command (Feeding Execution)',
                'Strategy (Feeding Plans)',
                'Facade (System Coordination)'
            ]
        }

        return Response(efficiency)