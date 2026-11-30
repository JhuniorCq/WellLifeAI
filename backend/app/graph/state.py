
from typing import TypedDict, Annotated
from langgraph.graph.message import add_messages


class WellLifeState(TypedDict):
    messages: Annotated[list, add_messages]

    # Información de la solicitud
    user_request: str
    next_agent: str

    # Resultado del Analista de Hábitos
    habit_analysis: str

    # Propuesta del Planificador de Bienestar
    wellness_proposal: str
    proposal_title: str
    proposal_description: str
    proposal_category: str
    proposal_frequency: str
    proposal_justification: str

    # Gestión de aprobación humana
    human_approval: str
    proposal_status: str
    
    # Resultado del guardado del objetivo
    goal_saved: bool
    saved_goal_result: str
    
    # Resultado del seguimiento
    follow_up_analysis: str
