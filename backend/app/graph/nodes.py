from langchain_core.messages import HumanMessage, AIMessage
from app.agents.habit_analyst import build_habit_analyst
from app.agents.wellness_planner import build_wellness_planner
from app.agents.follow_up import build_follow_up

def extract_agent_response(result: dict) -> str:
    """
    Extrae el texto de la última respuesta del agente.
    """
    content = result["messages"][-1].content

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        return "\n".join(
            block["text"]
            for block in content
            if isinstance(block, dict) and "text" in block
        )

    return str(content)


async def habit_analyst_node(state: dict) -> dict:
    """
    Ejecuta el Analista de Hábitos.
    """
    agent = await build_habit_analyst()

    request = f"""
    Analiza los hábitos recientes del usuario para atender
    la siguiente solicitud:

    {state["user_request"]}
    
    Consulta los registros de los últimos 7 días cuando
    sea necesario para realizar el análisis.
    """

    result = await agent.ainvoke({
        "messages": [HumanMessage(content=request)]
    })

    analysis = extract_agent_response(result)

    return {
        "habit_analysis": analysis,
        "messages": [AIMessage(content=analysis)]
    }

async def wellness_planner_node(state: dict) -> dict:
    agent = await build_wellness_planner()

    request = f"""
    Solicitud del usuario:
    {state["user_request"]}

    Análisis realizado por el Analista de Hábitos:
    {state["habit_analysis"]}

    Considera esta información para elaborar una propuesta
    de bienestar personalizada.

    Consulta las preferencias y los objetivos actuales
    mediante las herramientas MCP disponibles.

    No guardes ningún objetivo. La propuesta debe esperar
    la aprobación humana.
    """

    result = await agent.ainvoke({
        "messages": [
            HumanMessage(content=request)
        ]
    })

    structured_response = result.get("structured_response")

    if structured_response is None:
        raise ValueError(
            "El Planificador no generó una respuesta estructurada."
        )

    if hasattr(structured_response, "model_dump"):
        proposal = structured_response.model_dump()
    elif isinstance(structured_response, dict):
        proposal = structured_response
    else:
        raise TypeError(
            "El formato de respuesta del Planificador no es válido."
        )

    proposal_text = f"""
    **Propuesta de bienestar**

    **Título:** {proposal["title"]}

    **Descripción:** {proposal["description"]}

    **Categoría:** {proposal["category"]}

    **Frecuencia:** {proposal["frequency"]}

    **Justificación:** {proposal["justification"]}
    """

    return {
        "wellness_proposal": proposal_text,
        "proposal_title": proposal["title"],
        "proposal_description": proposal["description"],
        "proposal_category": proposal["category"],
        "proposal_frequency": proposal["frequency"],
        "proposal_justification": proposal["justification"],
        "messages": [
            AIMessage(content=proposal_text)
        ]
    }

async def follow_up_node(state: dict) -> dict:
    agent = await build_follow_up()

    request = f"""
    Solicitud del usuario:
    {state["user_request"]}

    Realiza el seguimiento de sus objetivos de bienestar.
    Consulta los objetivos registrados y el historial de bienestar
    utilizando las herramientas MCP disponibles.

    Analiza los datos encontrados sin inventar información.
    Si no existen registros suficientes, indícalo claramente.
    """

    result = await agent.ainvoke({
        "messages": [HumanMessage(content=request)]
    })

    analysis = extract_agent_response(result)

    return {
        "follow_up_analysis": analysis,
        "messages": [AIMessage(content=analysis)]
    }