from abc import ABC, abstractmethod
from decimal import Decimal


class FeedingStrategy(ABC):
    """Strategy Pattern - Estrategia abstracta de alimentación"""

    @abstractmethod
    def calculate_food_amount(self, base_amount, animal_count, **kwargs):
        """Calcular cantidad de alimento según la estrategia"""
        pass

    @abstractmethod
    def get_feeding_times(self):
        """Obtener horarios de alimentación"""
        pass

    @abstractmethod
    def get_food_type_modifier(self):
        """Obtener modificador del tipo de alimento"""
        pass

    @abstractmethod
    def get_description(self):
        """Descripción de la estrategia"""
        pass


class NormalFeedingStrategy(FeedingStrategy):
    """Estrategia de alimentación normal"""

    def calculate_food_amount(self, base_amount, animal_count, **kwargs):
        """Cantidad estándar de alimento"""
        return Decimal(base_amount * animal_count)

    def get_feeding_times(self):
        """Horarios normales: 3 veces al día"""
        return ['08:00', '13:00', '18:00']

    def get_food_type_modifier(self):
        """Sin modificación en el tipo de alimento"""
        return 'standard'

    def get_description(self):
        return "Alimentación estándar - 3 veces al día con cantidades normales"


class WinterFeedingStrategy(FeedingStrategy):
    """Estrategia de alimentación de invierno"""

    def calculate_food_amount(self, base_amount, animal_count, **kwargs):
        """30% más alimento en invierno para mantener temperatura corporal"""
        temperature = kwargs.get('temperature', 15)

        # Ajuste adicional según temperatura
        if temperature < 5:
            multiplier = 1.4
        elif temperature < 10:
            multiplier = 1.3
        else:
            multiplier = 1.2

        return Decimal(base_amount * animal_count * multiplier)

    def get_feeding_times(self):
        """Más frecuente en invierno: 4 veces al día"""
        return ['07:00', '11:00', '15:00', '19:00']

    def get_food_type_modifier(self):
        """Alimento con más calorías"""
        return 'high_calorie'

    def get_description(self):
        return "Alimentación de invierno - 4 veces al día con 30% más cantidad y alto en calorías"


class SummerFeedingStrategy(FeedingStrategy):
    """Estrategia de alimentación de verano"""

    def calculate_food_amount(self, base_amount, animal_count, **kwargs):
        """10% menos alimento en verano, pero más hidratación"""
        temperature = kwargs.get('temperature', 25)

        # Ajuste según temperatura
        if temperature > 35:
            multiplier = 0.85  # Menos apetito con mucho calor
        else:
            multiplier = 0.9

        return Decimal(base_amount * animal_count * multiplier)

    def get_feeding_times(self):
        """Evitar horas de calor: temprano y tarde"""
        return ['06:00', '11:00', '17:00', '20:00']

    def get_food_type_modifier(self):
        """Alimento con más contenido de agua"""
        return 'hydrating'

    def get_description(self):
        return "Alimentación de verano - Horarios frescos con alimento hidratante"


class IntensiveFeedingStrategy(FeedingStrategy):
    """Estrategia de alimentación intensiva para engorde"""

    def calculate_food_amount(self, base_amount, animal_count, **kwargs):
        """50% más alimento para engorde rápido"""
        days_to_market = kwargs.get('days_to_market', 90)

        # Ajuste según días restantes para venta
        if days_to_market < 30:
            multiplier = 1.7
        elif days_to_market < 60:
            multiplier = 1.5
        else:
            multiplier = 1.3

        return Decimal(base_amount * animal_count * multiplier)

    def get_feeding_times(self):
        """Alimentación frecuente: 5 veces al día"""
        return ['06:00', '10:00', '14:00', '18:00', '21:00']

    def get_food_type_modifier(self):
        """Alimento de engorde con proteínas"""
        return 'high_protein'

    def get_description(self):
        return "Alimentación intensiva - 5 veces al día con 50% más cantidad y alto en proteínas"


class SavingFeedingStrategy(FeedingStrategy):
    """Estrategia de ahorro - modo económico"""

    def calculate_food_amount(self, base_amount, animal_count, **kwargs):
        """20% menos alimento, optimizado"""
        waste_factor = kwargs.get('waste_factor', 0.1)

        # Reducir desperdicio y cantidad
        optimized_amount = base_amount * (1 - waste_factor) * 0.8

        return Decimal(optimized_amount * animal_count)

    def get_feeding_times(self):
        """Menos frecuente: 2 veces al día"""
        return ['08:00', '17:00']

    def get_food_type_modifier(self):
        """Alimento económico pero balanceado"""
        return 'economic'

    def get_description(self):
        return "Modo ahorro - 2 veces al día con cantidades optimizadas"


class FeedingContext:
    """Contexto para manejar estrategias de alimentación"""

    def __init__(self, strategy: FeedingStrategy = None):
        self._strategy = strategy or NormalFeedingStrategy()

    def set_strategy(self, strategy: FeedingStrategy):
        """Cambiar estrategia de alimentación"""
        self._strategy = strategy

    def calculate_feeding_plan(self, corral, **kwargs):
        """Calcular plan de alimentación para un corral"""
        from apps.animals.models import Corral

        # Obtener datos base del corral
        animal_count = corral.animals.count()

        # Cantidades base por tipo de animal (kg por animal por día)
        base_amounts = {
            'VACA': 25.0,
            'CERDO': 3.5,
            'GALLINA': 0.15
        }

        base_amount = base_amounts.get(corral.animal_type, 5.0)

        # Calcular cantidad según estrategia
        daily_amount = self._strategy.calculate_food_amount(
            base_amount,
            animal_count,
            **kwargs
        )

        # Obtener horarios
        feeding_times = self._strategy.get_feeding_times()

        # Cantidad por horario
        amount_per_feeding = daily_amount / len(feeding_times)

        return {
            'strategy': self._strategy.__class__.__name__,
            'description': self._strategy.get_description(),
            'daily_amount_kg': float(daily_amount),
            'feeding_times': feeding_times,
            'amount_per_feeding_kg': float(amount_per_feeding),
            'food_type_modifier': self._strategy.get_food_type_modifier(),
            'animal_count': animal_count,
            'corral': corral.name
        }