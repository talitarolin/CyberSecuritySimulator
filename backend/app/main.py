from __future__ import annotations

from datetime import datetime, timezone

from fastapi import Depends, FastAPI
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .models import Resultado
from .schemas import FeedbackInput, RankingItem, ResultadoInput, ResultadoOutput
from .services import registrar_resultado

Base.metadata.create_all(bind=engine)

app = FastAPI(title="CyberSecurity Simulator API", version="0.1.0")


@app.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/resultados", response_model=ResultadoOutput)
def criar_resultado(payload: ResultadoInput, db: Session = Depends(get_db)) -> ResultadoOutput:
    resultado = registrar_resultado(
        db,
        tempo_resposta_segundos=payload.tempo_resposta_segundos,
        cliques_inseguros=payload.cliques_inseguros,
        tentativas_mitigacao=payload.tentativas_mitigacao,
        ordem_acoes_correta=payload.ordem_acoes_correta,
    )
    return ResultadoOutput(
        indice_exposicao=resultado.indice_exposicao,
        metal=resultado.metal,
        titulo=resultado.titulo,
        data=resultado.data,
    )


@app.get("/ranking/diario", response_model=list[RankingItem])
def ranking_diario(db: Session = Depends(get_db)) -> list[RankingItem]:
    hoje = datetime.now(timezone.utc).date()
    consulta = (
        select(Resultado)
        .where(Resultado.data == hoje)
        .order_by(desc(Resultado.indice_exposicao), Resultado.tempo_execucao)
        .limit(5)
    )
    resultados = db.scalars(consulta).all()
    return [
        RankingItem(
            titulo=item.titulo,
            metal=item.metal,
            indice_exposicao=item.indice_exposicao,
            tempo_execucao=item.tempo_execucao,
        )
        for item in resultados
    ]


@app.post("/feedback")
def registrar_feedback(payload: FeedbackInput) -> dict[str, int | str]:
    return {
        "status": "recebido",
        "opcoes": len(payload.opcoes),
    }
