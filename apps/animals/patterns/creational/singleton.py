class AlimentadorGlobal:
    """Singleton Pattern - Sistema global de alimentación"""
    _instance = None
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        # Asegurar que solo se inicialice una vez
        if not AlimentadorGlobal._initialized:
            self.dispensadores = {}
            self.horarios_globales = []
            self.estrategia_actual = 'NORMAL'
            self.estado_sistema = 'ACTIVO'
            self.total_alimento_dispensado_hoy = 0
            self.alertas_activas = []
            AlimentadorGlobal._initialized = True

    def registrar_dispensador(self, corral_id, dispensador_info):
        """Registrar un dispensador de alimento"""
        self.dispensadores[corral_id] = dispensador_info
        return f"Dispensador registrado para corral {corral_id}"

    def dispensar_alimento(self, corral_id, cantidad_kg):
        """Dispensar alimento a un corral específico"""
        from apps.feeding.models import FeedingRecord
        from apps.animals.models import Corral
        from django.utils import timezone

        # ========== AUTO-REGISTRO SI NO EXISTE ==========
        if corral_id not in self.dispensadores:
            # Auto-registrar dispensador
            self.registrar_dispensador(
                corral_id,
                {
                    'modelo': 'AutoFeeder3000',
                    'capacidad': 500,
                    'estado': 'activo'
                }
            )
            print(f"✓ Dispensador auto-registrado para corral {corral_id}")
        # ================================================

        try:
            corral = Corral.objects.get(id=corral_id)

            # Crear registro de alimentación
            record = FeedingRecord.objects.create(
                corral=corral,
                executed_at=timezone.now(),
                quantity_dispensed=cantidad_kg,
                executed_by='SISTEMA_GLOBAL',
                success=True
            )

            self.total_alimento_dispensado_hoy += cantidad_kg

            return {
                "success": True,
                "message": f"Dispensados {cantidad_kg}kg en corral {corral_id}",
                "record_id": record.id
            }
        except Exception as e:
            return {"success": False, "message": str(e)}

    def cambiar_estrategia(self, nueva_estrategia):
        """Cambiar estrategia global de alimentación"""
        self.estrategia_actual = nueva_estrategia
        return f"Estrategia cambiada a: {nueva_estrategia}"

    def obtener_estado(self):
        """Obtener estado del sistema de alimentación"""
        return {
            'estado': self.estado_sistema,
            'estrategia': self.estrategia_actual,
            'dispensadores_activos': len(self.dispensadores),
            'alimento_dispensado_hoy': self.total_alimento_dispensado_hoy,
            'alertas': len(self.alertas_activas)
        }

    def agregar_alerta(self, alerta):
        """Agregar una alerta al sistema"""
        self.alertas_activas.append(alerta)

    def reset_daily_counter(self):
        """Resetear contador diario"""
        self.total_alimento_dispensado_hoy = 0
        self.alertas_activas = []