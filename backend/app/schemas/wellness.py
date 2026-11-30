
from typing import Literal

from pydantic import BaseModel, Field


class WellnessProposal(BaseModel):
    title: str = Field(
        description="Título breve del objetivo de bienestar."
    )

    description: str = Field(
        description="Descripción clara y flexible del objetivo."
    )

    category: Literal[
        "sleep",
        "physical_activity",
        "hydration",
        "wellbeing"
    ] = Field(
        description="Categoría del hábito relacionado."
    )

    frequency: str = Field(
        description="Frecuencia sugerida y adaptada al usuario."
    )

    justification: str = Field(
        description="Explicación de por qué se propone este objetivo."
    )
