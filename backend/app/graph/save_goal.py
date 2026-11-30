
import json

from app.core.mcp_client import get_mcp_tools


def extract_save_result(result) -> str:
    """
    Extrae el mensaje del resultado devuelto por MCP.
    """

    content = result

    # Si MCP devuelve un objeto con atributo content.
    if hasattr(result, "content"):
        content = result.content

    # Si devuelve una lista de bloques de contenido.
    if isinstance(content, list):
        for block in content:
            if isinstance(block, dict):
                text_content = block.get("text")
            else:
                text_content = getattr(block, "text", None)

            if text_content:
                try:
                    data = json.loads(text_content)

                    message = data.get(
                        "message",
                        "Objetivo de bienestar guardado correctamente."
                    )

                    goal = data.get("goal", {})
                    title = goal.get("title")

                    if title:
                        return f"{message} Objetivo: {title}."

                    return message

                except (json.JSONDecodeError, AttributeError):
                    return text_content

    # Si el resultado ya es un diccionario.
    if isinstance(content, dict):
        return content.get(
            "message",
            "Objetivo de bienestar guardado correctamente."
        )

    return str(content)


async def save_goal_node(state: dict) -> dict:
    """
    Guarda el objetivo mediante MCP después de
    recibir la aprobación humana.
    """

    if state.get("human_approval") != "approved":
        raise PermissionError(
            "No se puede guardar un objetivo sin aprobación humana."
        )

    tools = await get_mcp_tools()

    save_tool = next(
        (
            tool for tool in tools
            if tool.name == "save_wellness_goal"
        ),
        None
    )

    if save_tool is None:
        raise RuntimeError(
            "No se encontró la herramienta save_wellness_goal."
        )

    result = await save_tool.ainvoke({
        "title": state["proposal_title"],
        "description": state["proposal_description"],
        "category": state["proposal_category"],
        "frequency": state["proposal_frequency"]
    })

    return {
        "goal_saved": True,
        "saved_goal_result": extract_save_result(result)
    }
