
import asyncio
from pathlib import Path

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from app.graph.graph import build_welllife_graph


BASE_DIR = Path(__file__).resolve().parent
CHECKPOINT_DB_PATH = BASE_DIR / "data" / "checkpoints.sqlite"


async def main():

    CHECKPOINT_DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    thread_id = "welllife-test-001"

    config = {
        "configurable": {
            "thread_id": thread_id
        },
        "recursion_limit": 10
    }

    user_request = "¿Cómo han sido mis hábitos durante los últimos 7 días?"

    initial_state = {
        "messages": [
            HumanMessage(content=user_request)
        ],
        "user_request": user_request,
        "next_agent": "",
        "habit_analysis": "",
        "wellness_proposal": "",
        "human_approval": ""
    }

    print("Iniciando prueba de memoria conversacional...\n")

    # Primera apertura del Checkpointer.
    async with AsyncSqliteSaver.from_conn_string(
        str(CHECKPOINT_DB_PATH)
    ) as checkpointer:

        graph = build_welllife_graph(checkpointer)

        print("Ejecutando el grafo...\n")

        result = await graph.ainvoke(
            initial_state,
            config=config
        )

        print("Ejecución finalizada.")

        print("\nAnálisis generado:")
        print(result["habit_analysis"])

        # Consultar el estado guardado.
        snapshot = await graph.aget_state(config)

        print("\nCheckpoint guardado:")
        print("Thread ID:", thread_id)
        print("Valores del estado:", list(snapshot.values.keys()))

    # Segunda apertura: recuperar el estado persistido.
    print("\nCerrando y volviendo a abrir el Checkpointer...")

    async with AsyncSqliteSaver.from_conn_string(
        str(CHECKPOINT_DB_PATH)
    ) as checkpointer:

        graph = build_welllife_graph(checkpointer)

        restored_state = await graph.aget_state(config)

        print("\n========== ESTADO RECUPERADO ==========")

        print("Thread ID:", thread_id)
        print("Último agente seleccionado:",
              restored_state.values["next_agent"])

        print("\nAnálisis recuperado:")
        print(restored_state.values["habit_analysis"])

        print("\n========== FIN DE LA PRUEBA ==========")


if __name__ == "__main__":
    asyncio.run(main())
