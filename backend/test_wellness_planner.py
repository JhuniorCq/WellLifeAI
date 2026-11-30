
import asyncio

from langchain_core.messages import HumanMessage

from app.agents.wellness_planner import build_wellness_planner


async def main():
    agent = await build_wellness_planner()

    user_request = """
    Quiero establecer un objetivo para mejorar mis hábitos.
    """

    habit_analysis = """
    Se encontró un registro de sueño de 7 horas.
    No existen suficientes registros de otras categorías
    para identificar patrones de hábitos.
    """

    request = f"""
    Solicitud del usuario:
    {user_request}

    Análisis del Analista de Hábitos:
    {habit_analysis}

    Considera esta información y consulta las preferencias
    y los objetivos actuales mediante las herramientas MCP.
    Genera una propuesta adecuada siguiendo tus instrucciones.
    """

    result = await agent.ainvoke({
        "messages": [
            HumanMessage(content=request)
        ]
    })

    proposal = result.get("structured_response")

    if proposal is None:
        print("No se obtuvo una respuesta estructurada.")
        print(result)
        return

    if hasattr(proposal, "model_dump"):
        proposal = proposal.model_dump()

    print("\nPROPUESTA ESTRUCTURADA")
    print("======================")

    for field, value in proposal.items():
        print(f"{field}: {value}")


if __name__ == "__main__":
    asyncio.run(main())
