
from langchain_core.messages import HumanMessage

from app.core.llm import llm


SUPERVISOR_PROMPT = """
Eres el Supervisor de WellLife AI.

Tu responsabilidad es coordinar la ejecución de los agentes
según la solicitud del usuario.

AGENTES DISPONIBLES:

1. habit_analyst:
   Analiza los registros de hábitos del usuario.

2. wellness_planner:
   Propone objetivos y actividades de bienestar utilizando
   el análisis de hábitos y las preferencias del usuario.

3. follow_up:
   Consulta los objetivos registrados y analiza el progreso
   del usuario mediante su historial de bienestar.

REGLAS DE ENRUTAMIENTO:

1. Si el usuario solicita consultar el progreso,
   revisar sus objetivos, conocer sus avances o realizar
   un seguimiento de su bienestar:
   - Selecciona follow_up.

2. Si ya existe una propuesta de bienestar y la solicitud
   corresponde a esa propuesta, selecciona end.

3. Si el usuario solicita establecer objetivos, crear un
   plan o recibir propuestas de bienestar:
   - Si todavía no existe un análisis de hábitos,
     selecciona habit_analyst.
   - Si ya existe un análisis de hábitos,
     selecciona wellness_planner.

4. Si el usuario solicita únicamente analizar, revisar
   o consultar sus hábitos:
   - Si todavía no existe un análisis, selecciona habit_analyst.
   - Si ya existe un análisis, selecciona end.

5. Si el usuario solicita analizar sus hábitos y además
   proponer mejoras:
   - Si todavía no existe un análisis, selecciona habit_analyst.
   - Si ya existe un análisis, selecciona wellness_planner.

6. Si la tarea solicitada ya fue completada, selecciona end.

7. No inventes agentes ni selecciones nombres diferentes
   de los permitidos.

INFORMACIÓN DE LA EJECUCIÓN:

Solicitud del usuario:
{user_request}

¿Ya existe un análisis de hábitos?
{has_analysis}

Análisis disponible:
{habit_analysis}

¿Ya existe una propuesta de bienestar?
{has_proposal}

Propuesta disponible:
{wellness_proposal}

Responde exclusivamente con uno de estos valores:
habit_analyst
wellness_planner
follow_up
end
"""


async def supervisor_node(state: dict) -> dict:
    """
    Determina qué agente debe ejecutarse.
    """

    has_analysis = bool(state.get("habit_analysis"))
    has_proposal = bool(state.get("wellness_proposal"))

    prompt = SUPERVISOR_PROMPT.format(
        user_request=state.get("user_request", ""),
        has_analysis="Sí" if has_analysis else "No",
        habit_analysis=state.get("habit_analysis", "Ninguno"),
        has_proposal="Sí" if has_proposal else "No",
        wellness_proposal=state.get("wellness_proposal", "Ninguna")
    )

    response = await llm.ainvoke([
        HumanMessage(content=prompt)
    ])

    decision = response.content

    if isinstance(decision, list):
        decision = " ".join(
            block["text"]
            for block in decision
            if isinstance(block, dict) and "text" in block
        )

    decision = str(decision).strip().lower()

    allowed_decisions = {
        "habit_analyst",
        "wellness_planner",
        "follow_up",
        "end"
    }

    if decision not in allowed_decisions:
        decision = "end"

    return {
        "next_agent": decision
    }
