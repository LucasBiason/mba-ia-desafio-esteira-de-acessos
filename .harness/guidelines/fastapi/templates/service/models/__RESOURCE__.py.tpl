"""Modelo persistido; o contrato HTTP fica nos schemas."""
from microservice_toolkit import Base
from sqlalchemy import String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column


class __RESOURCE_CLASS__(Base):
    __tablename__ = "__RESOURCE_PLURAL__"
    __table_args__ = (UniqueConstraint("code", name="uq___RESOURCE___code"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(40), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
