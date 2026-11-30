
from langgraph.graph import StateGraph, START, END

from app.graph.state import WellLifeState
from app.graph.nodes import (
    habit_analyst_node,
    wellness_planner_node,
    follow_up_node
)
from app.graph.supervisor import supervisor_node
from app.graph.approval import human_approval_node
from app.graph.save_goal import save_goal_node


def build_welllife_graph(checkpointer=None):
    workflow = StateGraph(WellLifeState)

    # Nodos del sistema
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("habit_analyst", habit_analyst_node)
    workflow.add_node("wellness_planner", wellness_planner_node)
    workflow.add_node("follow_up", follow_up_node)
    workflow.add_node("human_approval", human_approval_node)
    workflow.add_node("save_goal", save_goal_node)

    # Inicio del flujo
    workflow.add_edge(START, "supervisor")

    # Enrutamiento del Supervisor
    workflow.add_conditional_edges(
        "supervisor",
        lambda state: state["next_agent"],
        {
            "habit_analyst": "habit_analyst",
            "wellness_planner": "wellness_planner",
            "follow_up": "follow_up",
            "end": END
        }
    )

    # Flujo del Analista de Hábitos
    workflow.add_edge("habit_analyst", "supervisor")

    # Flujo del Planificador
    workflow.add_edge("wellness_planner", "human_approval")

    # Aprobación humana antes de guardar
    workflow.add_conditional_edges(
        "human_approval",
        lambda state: (
            "save_goal"
            if state["human_approval"] == "approved"
            else "end"
        ),
        {
            "save_goal": "save_goal",
            "end": END
        }
    )

    # Guardar objetivo aprobado
    workflow.add_edge("save_goal", END)

    # Seguimiento: consulta y devuelve resultados
    workflow.add_edge("follow_up", END)

    return workflow.compile(checkpointer=checkpointer)
