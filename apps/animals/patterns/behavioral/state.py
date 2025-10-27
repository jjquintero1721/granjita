from abc import ABC, abstractmethod
from apps.animals.models import Animal, HealthState as HealthStateEnum


class AnimalHealthState(ABC):
    """State Pattern - Estado abstracto de salud animal"""

    @abstractmethod
    def feed(self, animal):
        """Comportamiento al alimentar"""
        pass

    @abstractmethod
    def vaccinate(self, animal):
        """Comportamiento al vacunar"""
        pass

    @abstractmethod
    def check_health(self, animal):
        """Comportamiento al revisar salud"""
        pass

    @abstractmethod
    def get_production_modifier(self):
        """Modificador de producción según estado"""
        pass

    @abstractmethod
    def get_food_consumption_modifier(self):
        """Modificador de consumo de alimento"""
        pass

    @abstractmethod
    def can_reproduce(self):
        """Si puede reproducirse en este estado"""
        pass

    @abstractmethod
    def get_state_name(self):
        """Nombre del estado"""
        pass


class HealthyState(AnimalHealthState):
    """Estado saludable"""

    def feed(self, animal):
        """Alimentación normal"""
        return {
            'success': True,
            'message': f'Animal {animal.tag_id} alimentado normalmente',
            'consumption': 'normal'
        }

    def vaccinate(self, animal):
        """Vacunación preventiva"""
        from apps.animals.models import VaccinationRecord
        from datetime import date, timedelta

        record = VaccinationRecord.objects.create(
            animal=animal,
            vaccine_name='Vacuna Preventiva Anual',
            vaccination_date=date.today(),
            next_vaccination_date=date.today() + timedelta(days=365),
            veterinarian='Sistema Automático'
        )

        return {
            'success': True,
            'message': 'Vacunación preventiva aplicada',
            'next_date': record.next_vaccination_date
        }

    def check_health(self, animal):
        """Chequeo rutinario"""
        return {
            'status': 'healthy',
            'message': 'Animal en perfecto estado de salud',
            'recommendations': ['Mantener dieta actual', 'Continuar monitoreo regular'],
            'next_check': 30  # días
        }

    def get_production_modifier(self):
        return 1.0  # Producción normal

    def get_food_consumption_modifier(self):
        return 1.0  # Consumo normal

    def can_reproduce(self):
        return True

    def get_state_name(self):
        return HealthStateEnum.SANO


class SickState(AnimalHealthState):
    """Estado enfermo"""

    def feed(self, animal):
        """Alimentación reducida o especial"""
        return {
            'success': True,
            'message': f'Animal {animal.tag_id} con dieta especial por enfermedad',
            'consumption': 'reduced',
            'special_food': True
        }

    def vaccinate(self, animal):
        """No se puede vacunar estando enfermo"""
        return {
            'success': False,
            'message': 'No se puede vacunar un animal enfermo',
            'recommendation': 'Esperar recuperación antes de vacunar'
        }

    def check_health(self, animal):
        """Chequeo médico urgente"""
        import random

        # Simular posibilidad de mejoría
        improving = random.random() > 0.3

        return {
            'status': 'sick',
            'message': 'Animal enfermo requiere atención',
            'improving': improving,
            'recommendations': [
                'Administrar medicación',
                'Aislamiento preventivo',
                'Monitoreo constante'
            ],
            'next_check': 1  # día
        }

    def get_production_modifier(self):
        return 0.3  # 70% menos producción

    def get_food_consumption_modifier(self):
        return 0.6  # 40% menos consumo

    def can_reproduce(self):
        return False

    def get_state_name(self):
        return HealthStateEnum.ENFERMO


class TreatmentState(AnimalHealthState):
    """Estado en tratamiento"""

    def feed(self, animal):
        """Alimentación controlada con suplementos"""
        return {
            'success': True,
            'message': f'Animal {animal.tag_id} con dieta terapéutica',
            'consumption': 'controlled',
            'supplements': True
        }

    def vaccinate(self, animal):
        """Vacunación según protocolo de tratamiento"""
        return {
            'success': False,
            'message': 'Vacunación pospuesta durante tratamiento',
            'recommendation': 'Completar tratamiento primero'
        }

    def check_health(self, animal):
        """Seguimiento de tratamiento"""
        import random

        treatment_progress = random.randint(40, 90)

        return {
            'status': 'under_treatment',
            'message': f'Tratamiento en progreso: {treatment_progress}%',
            'progress': treatment_progress,
            'recommendations': [
                'Continuar medicación',
                'Mantener aislamiento parcial',
                'Evaluar respuesta al tratamiento'
            ],
            'next_check': 3  # días
        }

    def get_production_modifier(self):
        return 0.5  # 50% menos producción

    def get_food_consumption_modifier(self):
        return 0.8  # 20% menos consumo

    def can_reproduce(self):
        return False

    def get_state_name(self):
        return HealthStateEnum.EN_TRATAMIENTO


class QuarantineState(AnimalHealthState):
    """Estado en cuarentena"""

    def feed(self, animal):
        """Alimentación aislada"""
        return {
            'success': True,
            'message': f'Animal {animal.tag_id} alimentado en aislamiento',
            'consumption': 'isolated',
            'location': 'quarantine_area'
        }

    def vaccinate(self, animal):
        """Protocolo especial de vacunación"""
        from apps.animals.models import VaccinationRecord
        from datetime import date, timedelta

        record = VaccinationRecord.objects.create(
            animal=animal,
            vaccine_name='Vacuna de Emergencia',
            vaccination_date=date.today(),
            next_vaccination_date=date.today() + timedelta(days=180),
            veterinarian='Protocolo Cuarentena',
            notes='Aplicada durante período de cuarentena'
        )

        return {
            'success': True,
            'message': 'Vacuna de emergencia aplicada',
            'protocol': 'quarantine',
            'isolation_days_remaining': 14
        }

    def check_health(self, animal):
        """Evaluación de cuarentena"""
        import random

        days_in_quarantine = random.randint(1, 21)
        clear_for_release = days_in_quarantine > 14 and random.random() > 0.3

        return {
            'status': 'quarantine',
            'message': f'En cuarentena día {days_in_quarantine}/21',
            'clear_for_release': clear_for_release,
            'recommendations': [
                'Mantener aislamiento total',
                'Monitoreo de síntomas',
                'Desinfección del área'
            ],
            'next_check': 1  # día
        }

    def get_production_modifier(self):
        return 0.0  # Sin producción en cuarentena

    def get_food_consumption_modifier(self):
        return 0.9  # 10% menos consumo por estrés

    def can_reproduce(self):
        return False

    def get_state_name(self):
        return HealthStateEnum.CUARENTENA


class AnimalHealthContext:
    """Contexto para manejar estados de salud"""

    def __init__(self, animal):
        self.animal = animal
        self._states = {
            HealthStateEnum.SANO: HealthyState(),
            HealthStateEnum.ENFERMO: SickState(),
            HealthStateEnum.EN_TRATAMIENTO: TreatmentState(),
            HealthStateEnum.CUARENTENA: QuarantineState()
        }
        self._current_state = self._states[animal.health_state]

    def transition_to(self, new_state_enum):
        """Transicionar a un nuevo estado"""
        if new_state_enum not in self._states:
            raise ValueError(f"Estado inválido: {new_state_enum}")

        old_state = self._current_state.get_state_name()
        self._current_state = self._states[new_state_enum]

        # Actualizar en la base de datos
        self.animal.health_state = new_state_enum
        self.animal.save()

        # Registrar transición
        from apps.animals.models import MedicalRecord
        MedicalRecord.objects.create(
            animal=self.animal,
            diagnosis=f'Transición de estado: {old_state} -> {new_state_enum}',
            treatment='Ajuste de protocolo según nuevo estado',
            check_date=timezone.now().date(),
            veterinarian='Sistema Automático',
            health_state_before=old_state,
            health_state_after=new_state_enum
        )

        return {
            'success': True,
            'previous_state': old_state,
            'new_state': new_state_enum,
            'timestamp': timezone.now()
        }

    def feed(self):
        """Alimentar según el estado actual"""
        return self._current_state.feed(self.animal)

    def vaccinate(self):
        """Vacunar según el estado actual"""
        return self._current_state.vaccinate(self.animal)

    def check_health(self):
        """Revisar salud según el estado actual"""
        result = self._current_state.check_health(self.animal)

        # Auto-transición basada en el resultado
        if result.get('clear_for_release'):
            self.transition_to(HealthStateEnum.SANO)
        elif result.get('improving') and self._current_state.get_state_name() == HealthStateEnum.ENFERMO:
            self.transition_to(HealthStateEnum.EN_TRATAMIENTO)
        elif result.get('progress', 0) > 80 and self._current_state.get_state_name() == HealthStateEnum.EN_TRATAMIENTO:
            self.transition_to(HealthStateEnum.SANO)

        return result

    def get_production_estimate(self):
        """Estimar producción según estado de salud"""
        base_production = float(self.animal.daily_production or 0)
        modifier = self._current_state.get_production_modifier()

        return {
            'base_production': base_production,
            'health_modifier': modifier,
            'estimated_production': base_production * modifier,
            'health_state': self._current_state.get_state_name()
        }

    def get_feeding_requirements(self):
        """Obtener requerimientos de alimentación"""
        modifier = self._current_state.get_food_consumption_modifier()

        # Cantidades base por tipo
        base_amounts = {
            'VACA': 25.0,
            'CERDO': 3.5,
            'GALLINA': 0.15
        }

        base = base_amounts.get(self.animal.animal_type, 5.0)

        return {
            'base_amount_kg': base,
            'health_modifier': modifier,
            'adjusted_amount_kg': base * modifier,
            'can_reproduce': self._current_state.can_reproduce()
        }