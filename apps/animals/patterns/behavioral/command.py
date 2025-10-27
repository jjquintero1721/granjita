from abc import ABC, abstractmethod
from datetime import datetime
from django.utils import timezone
import uuid


class Command(ABC):
    """Command Pattern - Interfaz de comando"""

    @abstractmethod
    def execute(self):
        """Ejecutar el comando"""
        pass

    @abstractmethod
    def undo(self):
        """Deshacer el comando"""
        pass

    @abstractmethod
    def get_description(self):
        """Obtener descripción del comando"""
        pass


class DispensarAlimentoCommand(Command):
    """Comando para dispensar alimento"""

    def __init__(self, corral_id, cantidad_kg):
        self.corral_id = corral_id
        self.cantidad_kg = cantidad_kg
        self.executed = False
        self.execution_time = None
        self.result = None
        self.command_id = str(uuid.uuid4())

    def execute(self):
        """Ejecutar dispensado de alimento"""
        from apps.animals.patterns.creational.singleton import AlimentadorGlobal
        from apps.animals.models import Corral

        if self.executed:
            return {'success': False, 'message': 'Comando ya ejecutado'}

        alimentador = AlimentadorGlobal()
        self.result = alimentador.dispensar_alimento(self.corral_id, self.cantidad_kg)

        # Actualizar nivel de alimento en corral
        try:
            corral = Corral.objects.get(id=self.corral_id)
            corral.food_level = min(100, corral.food_level + (self.cantidad_kg * 2))
            corral.save()
        except Corral.DoesNotExist:
            pass

        self.executed = True
        self.execution_time = timezone.now()

        return self.result

    def undo(self):
        """Deshacer dispensado (registrar devolución)"""
        from apps.feeding.models import FeedingRecord
        from apps.animals.models import Corral

        if not self.executed:
            return {'success': False, 'message': 'Comando no ha sido ejecutado'}

        try:
            # Crear registro de devolución
            corral = Corral.objects.get(id=self.corral_id)

            FeedingRecord.objects.create(
                corral=corral,
                executed_at=timezone.now(),
                quantity_dispensed=-self.cantidad_kg,  # Negativo para devolución
                command_id=self.command_id,
                executed_by='UNDO_COMMAND',
                notes=f'Devolución de comando {self.command_id}'
            )

            # Actualizar nivel de alimento
            corral.food_level = max(0, corral.food_level - (self.cantidad_kg * 2))
            corral.save()

            self.executed = False

            return {'success': True, 'message': 'Comando deshecho exitosamente'}

        except Exception as e:
            return {'success': False, 'message': str(e)}

    def get_description(self):
        return f"Dispensar {self.cantidad_kg}kg de alimento en corral {self.corral_id}"


class ActivarRiegoCommand(Command):
    """Comando para activar sistema de riego"""

    def __init__(self, zona_id, duracion_minutos):
        self.zona_id = zona_id
        self.duracion_minutos = duracion_minutos
        self.executed = False
        self.execution_time = None
        self.water_used = 0

    def execute(self):
        """Ejecutar activación de riego"""
        from apps.animals.patterns.structural.facade import SistemaRiego

        if self.executed:
            return {'success': False, 'message': 'Comando ya ejecutado'}

        sistema_riego = SistemaRiego()
        result = sistema_riego.activar_zona(self.zona_id, self.duracion_minutos)

        self.water_used = result.get('consumo_estimado', 0)
        self.executed = True
        self.execution_time = timezone.now()

        return result

    def undo(self):
        """Deshacer riego (solo registrar)"""
        if not self.executed:
            return {'success': False, 'message': 'Comando no ha sido ejecutado'}

        # En realidad no se puede "deshacer" el riego, solo registramos
        self.executed = False

        return {
            'success': True,
            'message': f'Registro de riego deshecho. Agua usada: {self.water_used}L'
        }

    def get_description(self):
        return f"Activar riego en zona {self.zona_id} por {self.duracion_minutos} minutos"


class AjustarClimatizacionCommand(Command):
    """Comando para ajustar climatización"""

    def __init__(self, temperatura, humedad):
        self.temperatura = temperatura
        self.humedad = humedad
        self.temperatura_anterior = None
        self.humedad_anterior = None
        self.executed = False

    def execute(self):
        """Ejecutar ajuste de climatización"""
        from apps.animals.patterns.structural.facade import SistemaClimatizacion

        if self.executed:
            return {'success': False, 'message': 'Comando ya ejecutado'}

        sistema = SistemaClimatizacion()

        # Guardar valores anteriores
        estado_actual = sistema.get_estado()
        self.temperatura_anterior = estado_actual['temperatura']
        self.humedad_anterior = estado_actual['humedad']

        # Ajustar
        result = sistema.ajustar(self.temperatura, self.humedad)
        self.executed = True

        return result

    def undo(self):
        """Restaurar climatización anterior"""
        from apps.animals.patterns.structural.facade import SistemaClimatizacion

        if not self.executed:
            return {'success': False, 'message': 'Comando no ha sido ejecutado'}

        if self.temperatura_anterior is not None:
            sistema = SistemaClimatizacion()
            result = sistema.ajustar(self.temperatura_anterior, self.humedad_anterior)
            self.executed = False
            return result

        return {'success': False, 'message': 'No hay valores anteriores para restaurar'}

    def get_description(self):
        return f"Ajustar climatización: {self.temperatura}°C, {self.humedad}% humedad"


class MacroCommand(Command):
    """Comando compuesto que ejecuta múltiples comandos"""

    def __init__(self, commands=None):
        self.commands = commands or []
        self.executed_commands = []

    def add_command(self, command):
        """Agregar comando a la lista"""
        self.commands.append(command)

    def execute(self):
        """Ejecutar todos los comandos"""
        results = []

        for command in self.commands:
            try:
                result = command.execute()
                results.append({
                    'command': command.get_description(),
                    'result': result
                })
                self.executed_commands.append(command)
            except Exception as e:
                results.append({
                    'command': command.get_description(),
                    'error': str(e)
                })

        return {
            'success': True,
            'executed': len(self.executed_commands),
            'total': len(self.commands),
            'results': results
        }

    def undo(self):
        """Deshacer todos los comandos ejecutados (en orden inverso)"""
        results = []

        for command in reversed(self.executed_commands):
            try:
                result = command.undo()
                results.append({
                    'command': command.get_description(),
                    'result': result
                })
            except Exception as e:
                results.append({
                    'command': command.get_description(),
                    'error': str(e)
                })

        self.executed_commands.clear()

        return {
            'success': True,
            'undone': len(results),
            'results': results
        }

    def get_description(self):
        descriptions = [cmd.get_description() for cmd in self.commands]
        return f"Macro comando con {len(self.commands)} comandos: {', '.join(descriptions)}"


class CommandInvoker:
    """Invocador de comandos - gestiona ejecución y historial"""

    def __init__(self):
        self.history = []
        self.current_index = -1

    def execute_command(self, command):
        """Ejecutar comando y agregarlo al historial"""
        result = command.execute()

        # Eliminar comandos posteriores si estamos en medio del historial
        if self.current_index < len(self.history) - 1:
            self.history = self.history[:self.current_index + 1]

        self.history.append(command)
        self.current_index += 1

        return result

    def undo(self):
        """Deshacer último comando"""
        if self.current_index >= 0:
            command = self.history[self.current_index]
            result = command.undo()
            self.current_index -= 1
            return result

        return {'success': False, 'message': 'No hay comandos para deshacer'}

    def redo(self):
        """Rehacer comando"""
        if self.current_index < len(self.history) - 1:
            self.current_index += 1
            command = self.history[self.current_index]
            return command.execute()

        return {'success': False, 'message': 'No hay comandos para rehacer'}

    def get_history(self):
        """Obtener historial de comandos"""
        return [
            {
                'index': i,
                'description': cmd.get_description(),
                'executed': i <= self.current_index
            }
            for i, cmd in enumerate(self.history)
        ]