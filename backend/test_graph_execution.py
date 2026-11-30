
import asyncio
from pathlib import Path

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.types import Command

from app.graph.graph import build_welllife_graph


async def main():
    checkpoint_db = (
        Path(__file__).resolve().parent
        / "data"
        / "checkpoints.sqlite"
    )

    user_request = (
        "Quiero establecer objetivos para mejorar mis hábitos saludables."
    )

    initial_state = {
        "messages": [
            HumanMessage(content=user_request)
        ],
        "user_request": user_request,
        "next_agent": "",
        "habit_analysis": "",
        "wellness_proposal": "",
        "proposal_title": "",
        "proposal_description": "",
        "proposal_category": "",
        "proposal_frequency": "",
        "proposal_justification": "",
        "human_approval": "pending",
        "proposal_status": "pending_approval",
        "goal_saved": False,
        "saved_goal_result": ""
    }

    config = {
        "configurable": {
            "thread_id": "welllife-hitl-category-test-002"
        },
        "recursion_limit": 15
    }

    async with AsyncSqliteSaver.from_conn_string(
        str(checkpoint_db)
    ) as checkpointer:

        graph = build_welllife_graph(checkpointer)

        print("\nINICIANDO GRAFO")
        print("================")

        # Primera ejecución: el grafo se detendrá en interrupt().
        paused_result = await graph.ainvoke(
            initial_state,
            config=config
        )

        print("\nPROPUESTA GENERADA")
        print("==================")
        print(paused_result.get("wellness_proposal"))

        print("\nINTERRUPCIÓN")
        print("============")
        print(paused_result.get("__interrupt__"))

        if not paused_result.get("__interrupt__"):
            raise RuntimeError(
                "El grafo no se detuvo en el nodo de aprobación."
            )

        print("\nREANUDANDO GRAFO")
        print("================")
        print("Decisión humana: approved")

        # Segunda ejecución: reanudar con el rechazo.
        result = await graph.ainvoke(
            Command(resume="approved"),
            config=config
        )

        print("\nRESULTADO FINAL")
        print("================")
        print("Aprobación:", result.get("human_approval"))
        print("Estado:", result.get("proposal_status"))
        print("Objetivo guardado:", result.get("goal_saved"))
        print("Siguiente agente:", result.get("next_agent"))

        print("\nDATOS DE LA PROPUESTA")
        print("=====================")
        print("Título:", result.get("proposal_title"))
        print("Descripción:", result.get("proposal_description"))
        print("Categoría:", result.get("proposal_category"))
        print("Frecuencia:", result.get("proposal_frequency"))

        print("\nRESULTADO DEL GUARDADO")
        print("======================")
        print(result.get("saved_goal_result"))


if __name__ == "__main__":
    asyncio.run(main())
