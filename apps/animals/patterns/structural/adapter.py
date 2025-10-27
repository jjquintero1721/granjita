from abc import ABC, abstractmethod
import json
from decimal import Decimal
from datetime import datetime


class ModernSensorInterface(ABC):
    """Interfaz esperada por el sistema moderno"""

    @abstractmethod
    def get_reading(self):
        """Retorna dict con formato: {'value': float, 'unit': str, 'timestamp': datetime}"""
        pass

    @abstractmethod
    def get_sensor_status(self):
        pass


class LegacySensor:
    """Sensor antiguo con formato incompatible"""

    def __init__(self, sensor_id, sensor_type):
        self.sensor_id = sensor_id
        self.sensor_type = sensor_type

    def read_raw_data(self):
        """Simula lectura de sensor legacy con formato propietario"""
        import random

        # Diferentes formatos según el tipo de sensor legacy
        if self.sensor_type == 'TEMP_OLD':
            # Formato: "T:25.5C,H:65%,TS:1234567890"
            temp = random.uniform(15, 30)
            return f"T:{temp:.1f}C,H:65%,TS:{int(datetime.now().timestamp())}"

        elif self.sensor_type == 'FOOD_OLD':
            # Formato: "LVL|85.5|KG|OK"
            level = random.uniform(0, 100)
            return f"LVL|{level:.1f}|PERC|OK"

        elif self.sensor_type == 'WEIGHT_OLD':
            # Formato JSON antiguo
            weight = random.uniform(100, 600)
            return json.dumps({
                'w': weight,
                'u': 'kg',
                't': str(datetime.now())
            })

        return "NO_DATA"

    def get_status_code(self):
        """Retorna código de estado legacy"""
        import random
        return random.choice([0, 1, 2])  # 0=OK, 1=WARNING, 2=ERROR


class LegacySensorAdapter(ModernSensorInterface):
    """Adapter Pattern - Adapta sensores legacy a la interfaz moderna"""

    def __init__(self, legacy_sensor):
        self.legacy_sensor = legacy_sensor
        self._parsers = {
            'TEMP_OLD': self._parse_temp_format,
            'FOOD_OLD': self._parse_food_format,
            'WEIGHT_OLD': self._parse_weight_format,
        }

    def get_reading(self):
        """Convierte datos legacy al formato moderno"""
        raw_data = self.legacy_sensor.read_raw_data()

        parser = self._parsers.get(self.legacy_sensor.sensor_type)
        if parser:
            return parser(raw_data)

        return {
            'value': 0,
            'unit': 'unknown',
            'timestamp': datetime.now(),
            'raw_value': raw_data
        }

    def get_sensor_status(self):
        """Convierte código de estado legacy a formato moderno"""
        status_code = self.legacy_sensor.get_status_code()
        status_map = {
            0: 'ACTIVE',
            1: 'WARNING',
            2: 'ERROR'
        }
        return status_map.get(status_code, 'UNKNOWN')

    def _parse_temp_format(self, raw_data):
        """Parser para formato de temperatura legacy"""
        # Formato: "T:25.5C,H:65%,TS:1234567890"
        parts = raw_data.split(',')
        temp_str = parts[0].replace('T:', '').replace('C', '')

        return {
            'value': float(temp_str),
            'unit': '°C',
            'timestamp': datetime.now(),
            'raw_value': raw_data
        }

    def _parse_food_format(self, raw_data):
        """Parser para formato de nivel de comida legacy"""
        # Formato: "LVL|85.5|PERC|OK"
        parts = raw_data.split('|')

        return {
            'value': float(parts[1]) if len(parts) > 1 else 0,
            'unit': '%',
            'timestamp': datetime.now(),
            'raw_value': raw_data
        }

    def _parse_weight_format(self, raw_data):
        """Parser para formato JSON de peso legacy"""
        try:
            data = json.loads(raw_data)
            return {
                'value': data.get('w', 0),
                'unit': data.get('u', 'kg'),
                'timestamp': datetime.fromisoformat(data.get('t', str(datetime.now()))),
                'raw_value': raw_data
            }
        except json.JSONDecodeError:
            return {
                'value': 0,
                'unit': 'kg',
                'timestamp': datetime.now(),
                'raw_value': raw_data
            }