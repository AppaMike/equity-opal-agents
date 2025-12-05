from typing import Dict, Any, List
from .base import Agent

class PlannerAgent(Agent):
    def handle(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        text = (payload.get("text") or "").lower().strip()

        # 1) Manejo de saludos y frases generales
        greetings = ["hola", "buenas", "hey", "qué tal", "saludo"]
        if any(g in text for g in greetings):
            return {
                "agent": self.name,
                "needs_clarification": True,
                "question": "¡Hola! ¿Tu consulta es técnica, permisos, inventario, dealer/CRM o post-instalación?"
            }

        # 2) Categorías más estrictas
        categories = {
            "permisos": [
                "permit", "permiso", "inspection", "inspección",
                "ahj", "interconexion", "pto", "interconnection"
            ],

            "inventario": [
                "inventario", "stock", "disponible", "unidades",
                "material", "logistica", "restock"
            ],

            "cliente": [
                "dealer", "registrar dealer", "nuevo dealer",
                "onboarding", "cliente", "crm", "lead", "prospecto"
            ],

            "post": [
                "no reporta", "offline", "no aparece", "no genera en app",
                "app no muestra", "monitoreo", "monitor",
                "gateway", "wifi", "ethernet"
            ],

            "tech": [
                "no enciende", "no prende", "no funciona", "no genera",
                "apagado", "inversor", "panel", "string",
                "error", "falla", "diagnóstico", "voltaje",
                "nec", "desbalance"
            ]
        }

        # 3) Identificar rutas detectadas
        routes: List[str] = []
        for route, keywords in categories.items():
            if any(kw in text for kw in keywords):
                routes.append(route)

        # 4) Si no detecta nada
        if not routes:
            return {
                "agent": self.name,
                "needs_clarification": True,
                "question": "¿Tu consulta es técnica, permisos, inventario, dealer/CRM o post-instalación?"
            }

        # 5) Resolución de prioridades (para evitar respuestas dobles)
        priority_order = ["tech", "post", "permisos", "inventario", "cliente"]

        selected = None
        for p in priority_order:
            if p in routes:
                selected = p
                break

        agent_map = {
            "permisos": "permits",
            "inventario": "inventory",
            "cliente": "crm",
            "post": "post_installation",
            "tech": "tech_gpt"
        }

        final_agent = agent_map[selected]

        plan = {
            "steps": [{"task": f"consulta_{final_agent}", "agent": final_agent}],
            "routes": [final_agent],
            "compose_final_answer": True
        }

        return {
            "agent": self.name,
            "plan": plan,
            "routes": [final_agent]
        }
