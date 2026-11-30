
import asyncio
from pathlib import Path

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from app.graph.graph import build_welllife_graph


async def main():
    checkpoint_db = (
        Path(__file__).resolve().parent
        / "data"
        / "checkpoints.sqlite"
    )

    user_request = (
        "¿Cómo voy con mis objetivos de bienestar durante los últimos 7 días?"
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
        "human_approval": "",
        "proposal_status": "",
        "goal_saved": False,
        "saved_goal_result": "",
        "follow_up_analysis": ""
    }

    config = {
        "configurable": {
            "thread_id": "welllife-follow-up-test-001"
        },
        "recursion_limit": 15
    }

    async with AsyncSqliteSaver.from_conn_string(
        str(checkpoint_db)
    ) as checkpointer:

        graph = build_welllife_graph(checkpointer)

        print("\nINICIANDO SEGUIMIENTO")
        print("=====================")

        result = await graph.ainvoke(
            initial_state,
            config=config
        )

        print("\nSIGUIENTE AGENTE")
        print("================")
        print(result.get("next_agent"))

        print("\nRESULTADO DEL SEGUIMIENTO")
        print("=========================")
        print(
            result.get(
                "follow_up_analysis",
                "No se obtuvo ningún resultado."
            )
        )


if __name__ == "__main__":
    asyncio.run(main())

