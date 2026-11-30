
from typing import Literal

from pydantic import BaseModel, Field


# Solicitud para probar Gemini directamente
class AIRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=4000
    )


class AIResponse(BaseModel):
    response: str


# Solicitud para conversar con WellLife AI
class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=4000
    )
    thread_id: str | None = None


# Datos de una propuesta de bienestar
class WellnessProposalResponse(BaseModel):
    title: str
    description: str
    category: str
    frequency: str
    justification: str


# Respuesta de la conversación
class ChatResponse(BaseModel):
    thread_id: str
    response: str
    status: Literal[
        "completed",
        "pending_approval"
    ]
    pending_approval: WellnessProposalResponse | None = None


# Solicitud para aprobar o rechazar una propuesta
class ApprovalRequest(BaseModel):
    thread_id: str = Field(
        min_length=1
    )
    decision: Literal[
        "approved",
        "rejected"
    ]
