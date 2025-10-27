from abc import ABC, abstractmethod
from typing import List
from datetime import datetime
from django.utils import timezone


class Subject(ABC):
    """Subject abstracto del patrón Observer"""

    def __init__(self):
        self._observers: List[Observer] = []

    def attach(self, observer):
        """Adjuntar un observador"""
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer):
        """Desacoplar un observador"""
        if observer in self._observers:
            self._observers.remove(observer)

    @abstractmethod
    def notify(self, event_data):
        """Notificar a todos los observadores"""
        pass


class Observer(ABC):
    """Observer abstracto"""

    @abstractmethod
    def update(self, subject, event_data):
        """Recibir actualización del subject"""
        pass


class SensorSubject(Subject):
    """Sensor como Subject que notifica cambios"""

    def __init__(self, sensor):
        super().__init__()
        self.sensor = sensor
        self._last_value = None
        self._state = 'NORMAL'

    def set_reading(self, value):
        """Establecer nueva lectura y notificar si hay cambios significativos"""
        from apps.sensors.models import SensorReading

        # Crear lectura
        reading = SensorReading.objects.create(
            sensor=self.sensor,
            value=value,
            timestamp=timezone.now()
        )

        # Verificar umbrales
        reading.check_thresholds()

        # Determinar si hay que notificar
        should_notify = False
        event_type = 'READING'

        if reading.is_alert:
            should_notify = True
            event_type = 'ALERT'
            self._state = 'ALERT'
        elif self._last_value is not None:
            # Notificar si hay cambio significativo (>10%)
            change_percent = abs((value - self._last_value) / self._last_value * 100)
            if change_percent > 10:
                should_notify = True
                event_type = 'SIGNIFICANT_CHANGE'

        self._last_value = value

        if should_notify:
            self.notify({
                'event_type': event_type,
                'sensor_id': self.sensor.id,
                'sensor_name': self.sensor.name,
                'value': value,
                'unit': self.sensor.unit,
                'timestamp': reading.timestamp,
                'is_alert': reading.is_alert,
                'alert_message': reading.alert_message
            })

        return reading

    def notify(self, event_data):
        """Notificar a todos los observadores"""
        for observer in self._observers:
            observer.update(self, event_data)


class AlertSystemObserver(Observer):
    """Sistema de alertas como observador"""

    def __init__(self):
        self.alerts = []

    def update(self, subject, event_data):
        """Recibir actualización y crear alerta si es necesario"""
        if event_data['event_type'] == 'ALERT':
            alert = {
                'id': len(self.alerts) + 1,
                'timestamp': event_data['timestamp'],
                'sensor_id': event_data['sensor_id'],
                'sensor_name': event_data['sensor_name'],
                'message': event_data['alert_message'],
                'value': event_data['value'],
                'unit': event_data['unit'],
                'severity': 'HIGH' if 'crítico' in event_data.get('alert_message', '').lower() else 'MEDIUM'
            }
            self.alerts.append(alert)

            # Aquí podrías enviar notificaciones por email, SMS, etc.
            self._send_notification(alert)

            return alert

    def _send_notification(self, alert):
        """Simular envío de notificación"""
        print(f"🚨 ALERTA: {alert['message']} - Sensor: {alert['sensor_name']}")

    def get_recent_alerts(self, limit=10):
        """Obtener alertas recientes"""
        return self.alerts[-limit:]


class DataLoggerObserver(Observer):
    """Logger de datos como observador"""

    def __init__(self):
        self.log_entries = []

    def update(self, subject, event_data):
        """Registrar todos los eventos"""
        log_entry = {
            'timestamp': event_data['timestamp'],
            'event_type': event_data['event_type'],
            'sensor_id': event_data['sensor_id'],
            'data': event_data
        }
        self.log_entries.append(log_entry)

        # Aquí podrías guardar en archivo o base de datos
        self._save_to_file(log_entry)

    def _save_to_file(self, log_entry):
        """Simular guardado en archivo"""
        # En producción, esto escribiría en un archivo real
        print(f"📝 LOG: {log_entry['timestamp']} - {log_entry['event_type']} - Sensor {log_entry['sensor_id']}")


class AutomaticResponseObserver(Observer):
    """Sistema de respuesta automática como observador"""

    def __init__(self):
        self.actions_taken = []

    def update(self, subject, event_data):
        """Tomar acciones automáticas según el evento"""
        from apps.animals.patterns.creational.singleton import AlimentadorGlobal

        action = None

        # Respuestas automáticas según tipo de sensor y evento
        if event_data['event_type'] == 'ALERT':
            sensor = subject.sensor

            if sensor.sensor_type == 'FOOD' and event_data['value'] < 20:
                # Nivel de comida bajo - activar alimentación
                alimentador = AlimentadorGlobal()
                resultado = alimentador.dispensar_alimento(sensor.corral_id, 50)
                action = {
                    'type': 'AUTOMATIC_FEEDING',
                    'corral_id': sensor.corral_id,
                    'quantity': 50,
                    'result': resultado
                }

            elif sensor.sensor_type == 'TEMP' and event_data['value'] > 30:
                # Temperatura alta - activar ventilación
                action = {
                    'type': 'ACTIVATE_VENTILATION',
                    'corral_id': sensor.corral_id,
                    'temperature': event_data['value']
                }

            elif sensor.sensor_type == 'WATER' and event_data['value'] < 30:
                # Nivel de agua bajo - activar llenado
                action = {
                    'type': 'REFILL_WATER',
                    'corral_id': sensor.corral_id,
                    'level': event_data['value']
                }

        if action:
            action['timestamp'] = timezone.now()
            action['trigger_event'] = event_data
            self.actions_taken.append(action)
            print(f"🤖 ACCIÓN AUTOMÁTICA: {action['type']} en corral {action.get('corral_id', 'N/A')}")

        return action