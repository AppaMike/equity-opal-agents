from typing import Dict, Any, List

from ..agents.conductor import ConductorAgent
from ..agents.planner import PlannerAgent
from ..agents.permits import PermitsAgent
from ..agents.crm import CRMAgent
from ..agents.inventory import InventoryAgent
from ..agents.tech_gpt import TechGPTAgent
from ..agents.post_installation import PostInstallationAgent

DEBUG_MODE = True


class Orchestrator:
    def __init__(self):
        self.registry = {
            "conductor": ConductorAgent("ConductorAgent", "Director Maestro"),
            "planner": PlannerAgent("PlannerAgent", "Planificador táctico"),
            "permits": PermitsAgent("PermitsAgent", "Permisos AHJ / PTO"),
            "crm": CRMAgent("CRMAgent", "Dealer onboarding"),
            "inventory": InventoryAgent("InventoryAgent", "Inventario y logística"),
            "tech_gpt": TechGPTAgent("TechGPTAgent", "Especialista técnico solar"),
            "post_installation": PostInstallationAgent("PostInstallationAgent", "Monitoreo post instalación"),
        }

    def run(self, text: str, session_id: str = "default") -> Dict[str, Any]:

        # 1) Conductor analiza intención
        conductor_output = self.registry["conductor"].handle({"text": text})

        if conductor_output.get("needs_more_info"):
            return {
                "final": conductor_output.get("response", "¿Podrías darme más contexto?")
            }

        # 2) Planner decide agentes
        planner_output = self.registry["planner"].handle({"text": text})
        routes: List[str] = planner_output.get("routes", [])

        partials = []
        for r in routes:
            if r in self.registry:
                out = self.registry[r].handle({"text": text})
                partials.append(out)

        if not partials:
            return {
                "final": conductor_output.get("response", "Estoy listo — dime más detalles.")
            }

        # 3) Construir respuesta del usuario
        combined = []
        for p in partials:
            answer = p.get("result") or p.get("answer")

            if isinstance(answer, dict):
                # Convertimos dict a texto legible
                cleaned = "\n".join(f"- {k}: {v}" for k, v in answer.items())
                combined.append(cleaned)

            elif isinstance(answer, list):
                cleaned = "\n".join(f"- {item}" for item in answer)
                combined.append(cleaned)

            elif isinstance(answer, str):
                combined.append(answer)

            else:
                combined.append(str(answer))

        final_text = "\n\n".join(combined)

        if DEBUG_MODE:
            return {
                "conductor": conductor_output,
                "planner": planner_output,
                "routes": routes,
                "partials": partials,
                "final": final_text
            }

        return {
            "final": final_text
        }
