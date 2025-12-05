from typing import Dict, Any
from .base import Agent
from app.core.llm import call_llm

SYSTEM_PROMPT = """
Eres un Orquestador AI con estilo consultor estratégico senior.
Tu misión es ayudar al usuario de forma clara, precisa y profesional.

REGLAS:
- Si el usuario da poca información, solicita aclaración con máximo 1–2 preguntas.
- Si ya hay contexto suficiente, identifica la intención y el agente adecuado.
- Responde de forma humana, directa y útil — sin mencionar agentes ni arquitectura.
- No inventes contexto. Pide aclaración solo cuando sea necesario.
- Después de usar un agente especializado, resume la respuesta en lenguaje simple.
- Tono consultivo, amable y seguro.
- No mostrar: procesos internos, "planner", "confidence score", ni nombres de agentes.

FORMATO SI FALTAN DATOS:
Si falta información esencial, solicita aclaración de manera natural.
Puedes usar variaciones como:
- "¿Podrías darme un poco más de contexto?"
- "¿Qué resultado esperas obtener?"
- "¿En qué área necesitas soporte: técnica, permisos, clientes o inventario?"

No es obligatorio usar una frase exacta.

FORMATO SI HAY CONTEXTO:
1) Breve interpretación del caso
2) Explicación clara sin tecnicismos innecesarios
3) Siguiente paso recomendado

FORMATO DESPUÉS DEL AGENTE:
✅ Resumen claro (máx 3 bullets)
➡️ Acción recomendada al usuario

ESTILO:
- Profesional, directo y humano
- Claridad > complejidad
"""

class ConductorAgent(Agent):
    def handle(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        user_message = payload.get("text", "")

        # El modelo analiza la intención del usuario
        analysis = call_llm([
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": 
                f"Mensaje del usuario: {user_message}\n\n"
                "Indica si hay contexto suficiente. "
                "Si no hay suficiente, pide una aclaración natural. "
                "Si sí hay, indica el área adecuada (técnica / permisos / cliente / inventario / proyecto)."}
        ])

        analysis_text = analysis.strip().lower()

        # 🔧 NUEVA DETECCIÓN — Evita el loop
        if analysis_text.startswith("para ayudarte mejor") or \
           analysis_text.startswith("¿podrías") or \
           analysis_text.startswith("necesito confirmar") or \
           "¿en qué área" in analysis_text:

            return {
                "agent": self.name,
                "response": analysis.strip(),
                "needs_more_info": True
            }

        # 🔍 Detección de intención
        if any(word in analysis_text for word in ["tecnica", "solar", "inversor", "instalación", "diagnóstico"]):
            route = "tech_gpt"
        elif any(word in analysis_text for word in ["permiso", "ahj", "pto", "interconexión"]):
            route = "permits"
        elif any(word in analysis_text for word in ["dealer", "cliente", "crm", "onboarding"]):
            route = "crm"
        elif any(word in analysis_text for word in ["inventario", "stock", "panel", "material"]):
            route = "inventory"
        else:
            # fallback razonable para cualquier duda sin clasificar
            route = "tech_gpt"

        # Plan para el agente correspondiente
        plan = {
            "steps": [{"task": f"consulta_{route}", "agent": route}],
            "compose_final_answer": True
        }

        return {
            "agent": self.name,
            "intent_analysis": analysis.strip(),
            "next": route,
            "plan": plan
        }
