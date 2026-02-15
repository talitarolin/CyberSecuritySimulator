from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from app.database import Base
from app.models import Resultado
from app.services import registrar_resultado


def test_registro_concorrente_cria_titulos_distintos() -> None:
    engine = create_engine(
        "sqlite:///./test_concurrency.db",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    session_local = sessionmaker(bind=engine)

    def worker() -> None:
        db: Session = session_local()
        try:
            registrar_resultado(
                db,
                tempo_resposta_segundos=70,
                cliques_inseguros=1,
                tentativas_mitigacao=1,
                ordem_acoes_correta=True,
            )
        finally:
            db.close()

    with ThreadPoolExecutor(max_workers=5) as executor:
        for _ in range(5):
            executor.submit(worker)

    db = session_local()
    try:
        titulos = db.scalars(select(Resultado.titulo)).all()
        assert len(titulos) == 5
        assert len(set(titulos)) == 5
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
