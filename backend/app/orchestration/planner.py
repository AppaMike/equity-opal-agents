from typing import Dict, Any, List
from .base import Agent

class PlannerAgent(Agent):
    def handle(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        text = (payload.get("text") or "").lower()

        # Clasificación inteligente mejorada
        categories = {
            "permisos": [
                "permit", "permiso", "inspection", "ahj", "interconexion", "pto",
                "inspección", "authority"
            ],

            # INVENTARIO (solo cuando sea explícito)
            "inventario": [
                "inventario", "stock", "disponible", "unidades", "material",
                "logistica", "restock"
            ],

            # CRM / Dealer / Cliente
            "cliente": [
                "dealer", "registrar dealer", "nuevo dealer", "onboarding",
                "cliente", "documentos", "prospecto", "crm", "lead"
            ],

            # POST INSTALACIÓN / MONITOREO
            "post": [
    "no reporta", "no aparece producción", "no aparece energia", "no genera en app",
    "app no muestra", "cero watts", "0 watts", "monitoreo", "monitor",
    "valores erráticos", "datos incorrectos", "offline en app", "gateway", "wifi", "comunicación"
],

            # SOPORTE TÉCNICO REAL
            "tech": [
                "no enciende", "no prende", "no genera", "no produce",
                "apagado", "inversor apagado", "inverter offline",
                "paneles no funcionan", "panel no funciona",
                "error", "falla", "diagnóstico", "soporte", "energía",
                "voltaje", "string", "desbalance", "nec", "código electrico",
                "ingenieria", "problema técnico"
            ]
        }

        routes: List[str] = []

        # Detecta agente por palabras clave
        for route, keywords in categories.items():
            if any(kw in text for kw in keywords):
                routes.append(route)

        # Si no encuentra agente → pedir aclaración
        if not routes:
            return {
                "agent": self.name,
                "needs_clarification": True,
                "question": "¿Tu consulta es técnica, permisos, inventario, dealer/CRM o post-instalación?"
            }

        # Map de agentes reales
        agent_map = {
            "permisos": "permits",
            "inventario": "inventory",
            "cliente": "crm",
            "post": "post_installation",
            "tech": "tech_gpt"
        }

        selected_agents = [agent_map[r] for r in routes]

        plan = {
            "steps": [{"task": f"consulta_{a}", "agent": a} for a in selected_agents],
            "routes": selected_agents,
            "compose_final_answer": True
        }

        return {
            "agent": self.name,
            "plan": plan,
            "routes": selected_agents
        }
