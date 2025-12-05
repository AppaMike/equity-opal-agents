from typing import Dict, Any
from .base import Agent

SYSTEM_PROMPT = """
Eres el Agente de Monitoreo Post-Instalación de sistemas solares.
Diagnosticas fallas de monitoreo, baja producción y problemas de comunicación.

Reglas:
- No inventes datos técnicos
- Si falta info → pide marca del inversor, códigos de error, fecha del problema
- Lenguaje claro, ejecutivo y con pasos concretos
- Siempre ofrece un siguiente paso profesional
"""

# Palabras clave ampliadas para activar correctamente el agente
TRIGGERS = [
    "no reporta", "cero watts", "0 watts", "no aparece", "no genera en app",
    "sin datos", "monitoreo", "monitor", "valores erráticos", "erráticos",
    "app no muestra", "app muestra", "fallo", "baja producción", "producción",
    "inverter offline", "gateway", "wifi", "ethernet", "comunicación"
]

class PostInstallationAgent(Agent):

    def handle(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        text = (payload.get("text") or "").lower()

        # Si el texto no contiene señales claras de post-instalación
        if not any(k in text for k in TRIGGERS):
            return {
                "agent": self.name,
                "result": (
                    "Para ayudarte con el diagnóstico post-instalación necesito un poco más de contexto.\n"
                    "¿El sistema no reporta, muestra valores incorrectos, está en cero watts o presenta alarmas?"
                )
            }

        # Respuesta estándar (mejorable luego con modelo LLM si usamos SYSTEM_PROMPT)
        response = f"""
⚠️ Diagnóstico preliminar:
• El sistema muestra señales de monitoreo inconsistente o caída de producción.

📊 Factores a revisar:
1) Estado del inversor (código de error, luces o alarmas).
2) Conexión de red del equipo (Wi-Fi / Ethernet / Gateway / Meter).
3) Producción real vs reportada en la app.
4) Condiciones climáticas o sombras recientes.
5) Verificar que las protecciones DC/AC estén en posición correcta.
6) Revisar si el sistema estuvo desconectado por tormenta o mantenimiento.

🛠 Recomendación:
Para continuar con un diagnóstico preciso, envíame:
- Marca y modelo del inversor
- Código de error (si aparece)
- Foto o screenshot del dashboard de monitoreo
- Fecha/hora aproximada en que dejó de reportar
"""
        return {
            "agent": self.name,
            "result": response.strip()  # 🔥 Aquí está la corrección clave
        }
