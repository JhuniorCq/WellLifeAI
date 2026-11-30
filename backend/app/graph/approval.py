
from langgraph.types import interrupt


async def human_approval_node(state: dict) -> dict:
    """
    Pausa el grafo y espera la decisión del usuario
    sobre la propuesta de bienestar.
    """

    proposal = {
        "title": state["proposal_title"],
        "description": state["proposal_description"],
        "category": state["proposal_category"],
        "frequency": state["proposal_frequency"],
        "justification": state["proposal_justification"]
    }

    decision = interrupt({
        "type": "wellness_proposal_approval",
        "message": "Se requiere tu aprobación para guardar este objetivo.",
        "proposal": proposal
    })

    if decision == "approved":
        return {
            "human_approval": "approved",
            "proposal_status": "approved"
        }

    return {
        "human_approval": "rejected",
        "proposal_status": "rejected"
    }
