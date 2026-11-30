
import logging
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request
from langchain_core.messages import HumanMessage
from langgraph.types import Command

from app.core.llm import llm
from app.schemas.ai import (
    AIRequest,
    AIResponse,
    ChatRequest,
    ChatResponse,
    ApprovalRequest,
    WellnessProposalResponse
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai", tags=["AI"])

def get_pending_approval(snapshot):
    for task in snapshot.tasks:
        for interrupt in task.interrupts:
            interrupt_data = interrupt.value

            if (
                isinstance(interrupt_data, dict)
                and interrupt_data.get("type") == "wellness_proposal_approval"
            ):
                return interrupt_data

    return None

# --------------------------------------------------
# 1. Probar Gemini directamente
# --------------------------------------------------

@router.post("/test", response_model=AIResponse)
async def test_gemini(request: AIRequest):
    try:
        result = await llm.ainvoke(request.message)
        content = result.content

        if isinstance(content, str):
            response_text = content
        elif isinstance(content, list):
            response_text = "\n".join(
                block["text"] for block in content
                if isinstance(block, dict) and block.get("type") == "text"
            )
        else:
            response_text = str(content)

        return AIResponse(response=response_text)

    except Exception:
        logger.exception("Error al comunicarse con Gemini")
        raise HTTPException(
            status_code=502,
            detail="No se pudo obtener una respuesta del modelo Gemini."
        )


# --------------------------------------------------
# 2. Conversar con WellLife AI
# --------------------------------------------------

@router.post("/chat", response_model=ChatResponse)
async def chat_with_welllife(
    request: ChatRequest,
    http_request: Request
):
    try:
        graph = http_request.app.state.graph

        thread_id = request.thread_id or str(uuid4())

        config = {
            "configurable": {"thread_id": thread_id},
            "recursion_limit": 15
        }

        initial_state = {
            "messages": [HumanMessage(content=request.message)],
            "user_request": request.message,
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
        
        snapshot = await graph.aget_state(config)
        pending_approval = get_pending_approval(snapshot)

        if pending_approval:
            raise HTTPException(
                status_code=409,
                detail="Esta conversación tiene una propuesta pendiente de aprobación. Debes aprobarla o rechazarla antes de enviar otro mensaje."
            )

        result = await graph.ainvoke(initial_state, config=config)

        # Verificar si el grafo quedó esperando aprobación humana.
        interrupts = result.get("__interrupt__", [])

        if interrupts:
            interrupt_data = interrupts[0].value
            proposal = interrupt_data.get("proposal", {})

            return ChatResponse(
                thread_id=thread_id,
                response=interrupt_data.get(
                    "message",
                    "Se requiere tu aprobación."
                ),
                status="pending_approval",
                pending_approval=WellnessProposalResponse(**proposal)
            )

        # Obtener la respuesta generada por el agente.
        response_text = (
            result.get("follow_up_analysis")
            or result.get("habit_analysis")
            or result.get("saved_goal_result")
            or result.get("wellness_proposal")
            or "No se obtuvo una respuesta."
        )

        return ChatResponse(
            thread_id=thread_id,
            response=response_text,
            status="completed"
        )

    except Exception:
        logger.exception("Error al procesar la conversación")
        raise HTTPException(
            status_code=500,
            detail="No se pudo procesar la solicitud de WellLife AI."
        )


# --------------------------------------------------
# 3. Aprobar o rechazar una propuesta
# --------------------------------------------------

@router.post("/approval", response_model=ChatResponse)
async def approve_wellness_proposal(
    request: ApprovalRequest,
    http_request: Request
):
    try:
        graph = http_request.app.state.graph

        config = {
            "configurable": {"thread_id": request.thread_id},
            "recursion_limit": 15
        }
        
        snapshot = await graph.aget_state(config)
        pending_approval = get_pending_approval(snapshot)

        if not pending_approval:
            raise HTTPException(
                status_code=409,
                detail="No existe una propuesta pendiente de aprobación para esta conversación."
            )

        result = await graph.ainvoke(
            Command(resume=request.decision),
            config=config
        )

        if request.decision == "approved":
            response_text = (
                result.get("saved_goal_result")
                or "El objetivo fue aprobado y procesado."
            )
        else:
            response_text = (
                "La propuesta fue rechazada. No se guardó el objetivo."
            )

        return ChatResponse(
            thread_id=request.thread_id,
            response=response_text,
            status="completed"
        )
        
    except HTTPException:
        raise
      
    except Exception:
        logger.exception("Error al procesar la aprobación")
        raise HTTPException(
            status_code=400,
            detail="No se pudo procesar la aprobación de la propuesta."
        )
