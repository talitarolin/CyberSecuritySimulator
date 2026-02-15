from __future__ import annotations

from datetime import datetime, timezone
from random import choice

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .models import Resultado

TITULO_PREFIXOS = [
    "Guardião",
    "Sentinela",
    "Radar",
    "Escudo",
    "Analista",
]
TITULO_SUFIXOS = [
    "Cauteloso",
    "Digital",
    "Antiphishing",
    "de Confiança",
    "Resiliente",
]


def calcular_indice_exposicao(
    *,
    tempo_resposta_segundos: int,
    cliques_inseguros: int,
    tentativas_mitigacao: int,
    ordem_acoes_correta: bool,
) -> float:
    base = 100.0
    penalidade_tempo = min(tempo_resposta_segundos / 6, 25)
    penalidade_cliques = min(cliques_inseguros * 12, 60)
    bonus_mitigacao = min(tentativas_mitigacao * 4, 20)
    bonus_ordem = 10 if ordem_acoes_correta else 0
    indice = base - penalidade_tempo - penalidade_cliques + bonus_mitigacao + bonus_ordem
    return round(max(0.0, min(indice, 100.0)), 2)


def classificar_metal(indice_exposicao: float) -> str:
    if indice_exposicao >= 80:
        return "Ouro"
    if indice_exposicao >= 60:
        return "Prata"
    return "Bronze"


def gerar_titulo_unico(db: Session, data_ref: datetime) -> str:
    data_atual = data_ref.date()
    for _ in range(25):
        candidato = f"{choice(TITULO_PREFIXOS)} {choice(TITULO_SUFIXOS)}"
        existe = db.scalar(
            select(Resultado.id).where(Resultado.data == data_atual, Resultado.titulo == candidato)
        )
        if not existe:
            return candidato
    return f"Operador-{data_ref.strftime('%Y%m%d%H%M%S%f')}"


def registrar_resultado(db: Session, *, tempo_resposta_segundos: int, cliques_inseguros: int, tentativas_mitigacao: int, ordem_acoes_correta: bool) -> Resultado:
    agora = datetime.now(timezone.utc)
    indice = calcular_indice_exposicao(
        tempo_resposta_segundos=tempo_resposta_segundos,
        cliques_inseguros=cliques_inseguros,
        tentativas_mitigacao=tentativas_mitigacao,
        ordem_acoes_correta=ordem_acoes_correta,
    )
    metal = classificar_metal(indice)

    for _ in range(3):
        titulo = gerar_titulo_unico(db, agora)
        resultado = Resultado(
            data=agora.date(),
            indice_exposicao=indice,
            tempo_execucao=tempo_resposta_segundos,
            metal=metal,
            titulo=titulo,
        )
        db.add(resultado)
        try:
            db.commit()
            db.refresh(resultado)
            return resultado
        except IntegrityError:
            db.rollback()

    resultado = Resultado(
        data=agora.date(),
        indice_exposicao=indice,
        tempo_execucao=tempo_resposta_segundos,
        metal=metal,
        titulo=f"Operador-{agora.strftime('%H%M%S%f')}",
    )
    db.add(resultado)
    db.commit()
    db.refresh(resultado)
    return resultado
