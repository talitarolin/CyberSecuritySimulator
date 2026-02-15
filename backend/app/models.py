from __future__ import annotations

from datetime import date

from sqlalchemy import Date, Float, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Resultado(Base):
    __tablename__ = "resultados"
    __table_args__ = (UniqueConstraint("data", "titulo", name="uq_resultados_data_titulo"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    data: Mapped[date] = mapped_column(Date, index=True)
    indice_exposicao: Mapped[float] = mapped_column(Float)
    tempo_execucao: Mapped[int] = mapped_column(Integer)
    metal: Mapped[str] = mapped_column(String(10), index=True)
    titulo: Mapped[str] = mapped_column(String(120))
