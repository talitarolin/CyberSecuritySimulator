from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class ResultadoInput(BaseModel):
    tempo_resposta_segundos: int = Field(gt=0, le=900)
    cliques_inseguros: int = Field(ge=0, le=30)
    tentativas_mitigacao: int = Field(ge=0, le=30)
    ordem_acoes_correta: bool


class ResultadoOutput(BaseModel):
    indice_exposicao: float
    metal: Literal["Bronze", "Prata", "Ouro"]
    titulo: str
    data: date


class RankingItem(BaseModel):
    titulo: str
    metal: str
    indice_exposicao: float
    tempo_execucao: int


class FeedbackInput(BaseModel):
    opcoes: list[str] = Field(default_factory=list, max_length=6)
    comentario: str | None = Field(default=None, max_length=500)
