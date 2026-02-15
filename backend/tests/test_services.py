from __future__ import annotations

from datetime import datetime, timezone, timedelta

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from app.database import Base
from app.models import Resultado
from app.services import calcular_indice_exposicao, classificar_metal, gerar_titulo_unico, registrar_resultado


def make_db() -> Session:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    local = sessionmaker(bind=engine)
    return local()


def test_calculo_pontuacao_faixas() -> None:
    indice = calcular_indice_exposicao(
        tempo_resposta_segundos=40,
        cliques_inseguros=1,
        tentativas_mitigacao=2,
        ordem_acoes_correta=True,
    )
    assert indice == 99.33
    assert classificar_metal(indice) == "Ouro"


def test_titulo_unico_no_mesmo_dia() -> None:
    db = make_db()
    agora = datetime.now(timezone.utc)
    db.add(
        Resultado(
            data=agora.date(),
            indice_exposicao=80.0,
            tempo_execucao=45,
            metal="Ouro",
            titulo="Guardião Cauteloso",
        )
    )
    db.commit()

    titulo = gerar_titulo_unico(db, agora)
    assert titulo != "Guardião Cauteloso"


def test_registro_respeita_reset_diario() -> None:
    db = make_db()
    ontem = datetime.now(timezone.utc) - timedelta(days=1)
    db.add(
        Resultado(
            data=ontem.date(),
            indice_exposicao=70,
            tempo_execucao=80,
            metal="Prata",
            titulo="Sentinela Digital",
        )
    )
    db.commit()

    registrar_resultado(
        db,
        tempo_resposta_segundos=55,
        cliques_inseguros=2,
        tentativas_mitigacao=1,
        ordem_acoes_correta=False,
    )

    hoje = datetime.now(timezone.utc).date()
    de_hoje = db.scalars(select(Resultado).where(Resultado.data == hoje)).all()
    de_ontem = db.scalars(select(Resultado).where(Resultado.data == ontem.date())).all()
    assert len(de_hoje) == 1
    assert len(de_ontem) == 1
