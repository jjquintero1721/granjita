from apps.animals.patterns.creational.singleton import AlimentadorGlobal
from apps.sensors.models import Sensor, SensorReading
from apps.feeding.models import FeedingSchedule
from apps.animals.models import Corral, Animal
from django.utils import timezone
from django.db.models import Avg, Count


class GranjaFacade:
    """Facade Pattern - Interfaz simplificada para el sistema complejo de la granja"""

    def __init__(self):
        self.alimentador = AlimentadorGlobal()
        self._init_subsystems()

    def _init_subsystems(self):
        """Inicializar subsistemas"""
        self.sistema_riego = SistemaRiego()
        self.sistema_monitoreo = SistemaMonitoreo()
        self.sistema_alertas = SistemaAlertas()
        self.sistema_climatizacion = SistemaClimatizacion()

    # ========== Métodos simplificados para el usuario ==========

    def alimentar_corral(self, corral_id, cantidad_kg=None):
        """Alimentar un corral específico"""
        try:
            corral = Corral.objects.get(id=corral_id)

            # Si no se especifica cantidad, calcular según número de animales
            if cantidad_kg is None:
                cantidad_kg = self._calcular_cantidad_alimento(corral)

            # Dispensar alimento
            resultado = self.alimentador.dispensar_alimento(corral_id, cantidad_kg)

            # Actualizar nivel de alimento en el corral
            if resultado['success']:
                corral.food_level = min(100, corral.food_level + (cantidad_kg * 2))
                corral.save()

                # Registrar en el sistema de monitoreo
                self.sistema_monitoreo.registrar_evento(
                    f"Alimentación exitosa en corral {corral.name}",
                    'FEEDING'
                )

            return resultado

        except Corral.DoesNotExist:
            return {"success": False, "message": f"Corral {corral_id} no encontrado"}

    def activar_riego(self, corral_id=None, duracion_minutos=15):
        """Activar sistema de riego"""
        if corral_id:
            return self.sistema_riego.activar_zona(corral_id, duracion_minutos)
        else:
            return self.sistema_riego.activar_general(duracion_minutos)

    def obtener_estado_general(self):
        """Obtener estado general de la granja"""
        return {
            'corrales': self._get_resumen_corrales(),
            'animales': self._get_resumen_animales(),
            'sensores': self._get_resumen_sensores(),
            'alertas': self.sistema_alertas.get_alertas_activas(),
            'clima': self.sistema_climatizacion.get_estado(),
            'alimentacion': self.alimentador.obtener_estado()
        }

    def verificar_sensores(self):
        """Verificar estado de todos los sensores y generar alertas si es necesario"""
        sensores = Sensor.objects.filter(status='ACTIVE')
        alertas = []

        for sensor in sensores:
            # Obtener última lectura
            ultima_lectura = sensor.readings.first()

            if ultima_lectura:
                # Verificar umbrales
                if sensor.min_threshold and ultima_lectura.value < sensor.min_threshold:
                    alerta = self.sistema_alertas.crear_alerta(
                        f"Sensor {sensor.name}: Valor bajo ({ultima_lectura.value}{sensor.unit})",
                        'WARNING',
                        sensor_id=sensor.id
                    )
                    alertas.append(alerta)

                elif sensor.max_threshold and ultima_lectura.value > sensor.max_threshold:
                    alerta = self.sistema_alertas.crear_alerta(
                        f"Sensor {sensor.name}: Valor alto ({ultima_lectura.value}{sensor.unit})",
                        'WARNING',
                        sensor_id=sensor.id
                    )
                    alertas.append(alerta)

        return {
            'sensores_verificados': sensores.count(),
            'alertas_generadas': len(alertas),
            'alertas': alertas
        }

    def ajustar_climatizacion(self, temperatura_objetivo=20.0, humedad_objetivo=60.0):
        """Ajustar sistema de climatización"""
        return self.sistema_climatizacion.ajustar(temperatura_objetivo, humedad_objetivo)

    def alimentacion_automatica(self):
        """Ejecutar alimentación automática según horarios programados"""
        ahora = timezone.now().time()
        schedules = FeedingSchedule.objects.filter(
            is_active=True,
            time__hour=ahora.hour,
            time__minute=ahora.minute
        )

        resultados = []
        for schedule in schedules:
            resultado = self.alimentar_corral(
                schedule.corral.id,
                float(schedule.quantity_kg)
            )
            resultados.append({
                'corral': schedule.corral.name,
                'resultado': resultado
            })

        return resultados

    def generar_reporte_diario(self):
        """Generar reporte diario de la granja"""
        return {
            'fecha': timezone.now().date(),
            'resumen_corrales': self._get_resumen_corrales(),
            'resumen_animales': self._get_resumen_animales(),
            'alertas_del_dia': self.sistema_alertas.get_alertas_hoy(),
            'consumo_alimento': self.alimentador.total_alimento_dispensado_hoy,
            'consumo_agua': self.sistema_riego.get_consumo_diario(),
            'produccion': self._get_produccion_diaria()
        }

    # ========== Métodos auxiliares privados ==========

    def _calcular_cantidad_alimento(self, corral):
        """Calcular cantidad de alimento según tipo y número de animales"""
        num_animales = corral.animals.count()

        # Cantidad base por tipo de animal (kg por animal)
        cantidades_base = {
            'VACA': 25.0,
            'CERDO': 3.5,
            'GALLINA': 0.15
        }

        cantidad_base = cantidades_base.get(corral.animal_type, 5.0)
        return num_animales * cantidad_base

    def _get_resumen_corrales(self):
        """Obtener resumen de corrales"""
        corrales = Corral.objects.all()
        return {
            'total': corrales.count(),
            'por_tipo': {
                tipo: corrales.filter(animal_type=tipo).count()
                for tipo in ['VACA', 'CERDO', 'GALLINA']
            },
            'ocupacion_promedio': corrales.annotate(
                ocupacion=Count('animals')
            ).aggregate(
                promedio=Avg('ocupacion')
            )['promedio'] or 0
        }

    def _get_resumen_animales(self):
        """Obtener resumen de animales"""
        animales = Animal.objects.filter(is_active=True)
        return {
            'total': animales.count(),
            'por_tipo': {
                tipo: animales.filter(animal_type=tipo).count()
                for tipo in ['VACA', 'CERDO', 'GALLINA']
            },
            'por_estado_salud': {
                estado: animales.filter(health_state=estado).count()
                for estado in ['SANO', 'ENFERMO', 'EN_TRATAMIENTO', 'CUARENTENA']
            }
        }

    def _get_resumen_sensores(self):
        """Obtener resumen de sensores"""
        sensores = Sensor.objects.all()
        return {
            'total': sensores.count(),
            'activos': sensores.filter(status='ACTIVE').count(),
            'con_error': sensores.filter(status='ERROR').count(),
            'legacy': sensores.filter(is_legacy=True).count()
        }

    def _get_produccion_diaria(self):
        """Obtener producción diaria"""
        from apps.animals.models import ProductionRecord
        hoy = timezone.now().date()

        produccion = ProductionRecord.objects.filter(date=hoy)
        return {
            'leche_litros': float(produccion.filter(
                animal__animal_type='VACA'
            ).aggregate(
                total=models.Sum('quantity')
            )['total'] or 0),
            'huevos': float(produccion.filter(
                animal__animal_type='GALLINA'
            ).aggregate(
                total=models.Sum('quantity')
            )['total'] or 0)
        }


# ========== Subsistemas auxiliares ==========

class SistemaRiego:
    """Subsistema de riego"""

    def __init__(self):
        self.estado = 'INACTIVO'
        self.consumo_diario = 0

    def activar_zona(self, zona_id, duracion_minutos):
        self.estado = 'ACTIVO'
        consumo = duracion_minutos * 10  # 10 litros por minuto
        self.consumo_diario += consumo
        return {
            'success': True,
            'mensaje': f'Riego activado en zona {zona_id} por {duracion_minutos} minutos',
            'consumo_estimado': consumo
        }

    def activar_general(self, duracion_minutos):
        self.estado = 'ACTIVO'
        consumo = duracion_minutos * 50  # 50 litros por minuto para todo
        self.consumo_diario += consumo
        return {
            'success': True,
            'mensaje': f'Riego general activado por {duracion_minutos} minutos',
            'consumo_estimado': consumo
        }

    def get_consumo_diario(self):
        return self.consumo_diario


class SistemaMonitoreo:
    """Subsistema de monitoreo"""

    def __init__(self):
        self.eventos = []

    def registrar_evento(self, descripcion, tipo):
        evento = {
            'timestamp': timezone.now(),
            'descripcion': descripcion,
            'tipo': tipo
        }
        self.eventos.append(evento)
        return evento

    def get_eventos_recientes(self, cantidad=10):
        return self.eventos[-cantidad:]


class SistemaAlertas:
    """Subsistema de alertas"""

    def __init__(self):
        self.alertas = []

    def crear_alerta(self, mensaje, nivel='INFO', **kwargs):
        alerta = {
            'id': len(self.alertas) + 1,
            'timestamp': timezone.now(),
            'mensaje': mensaje,
            'nivel': nivel,
            'metadata': kwargs
        }
        self.alertas.append(alerta)
        return alerta

    def get_alertas_activas(self):
        # Retornar últimas 20 alertas
        return self.alertas[-20:]

    def get_alertas_hoy(self):
        hoy = timezone.now().date()
        return [
            a for a in self.alertas
            if a['timestamp'].date() == hoy
        ]


class SistemaClimatizacion:
    """Subsistema de climatización"""

    def __init__(self):
        self.temperatura_actual = 20.0
        self.humedad_actual = 60.0
        self.estado = 'AUTO'

    def ajustar(self, temp_objetivo, humedad_objetivo):
        self.temperatura_actual = temp_objetivo
        self.humedad_actual = humedad_objetivo
        return {
            'success': True,
            'temperatura_objetivo': temp_objetivo,
            'humedad_objetivo': humedad_objetivo,
            'tiempo_estimado': '15 minutos'
        }

    def get_estado(self):
        return {
            'temperatura': self.temperatura_actual,
            'humedad': self.humedad_actual,
            'modo': self.estado
        }