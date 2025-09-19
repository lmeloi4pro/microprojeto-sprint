from datetime import date, datetime
from sqlalchemy import String, ForeignKey, Date, DateTime, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base

class Cliente(Base):
    __tablename__ = "clientes"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    nome: Mapped[str] = mapped_column(String(120))
    cpf: Mapped[str] = mapped_column(String(14), unique=True, index=True)
    data_nascimento: Mapped[date] = mapped_column(Date)
    veiculos = relationship("Veiculo", back_populates="cliente")
    propostas = relationship("Proposta", back_populates="cliente")

class Veiculo(Base):
    __tablename__ = "veiculos"
    id: Mapped[int] = mapped_column(primary_key=True)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("clientes.id"))
    placa: Mapped[str] = mapped_column(String(10), unique=True, index=True)
    ano: Mapped[int]
    modelo: Mapped[str] = mapped_column(String(80))
    uso: Mapped[str] = mapped_column(String(20))  # particular, app, comercial
    valor_referencia: Mapped[float] = mapped_column(Float)
    cliente = relationship("Cliente", back_populates="veiculos")
    propostas = relationship("Proposta", back_populates="veiculo")

class Cobertura(Base):
    __tablename__ = "coberturas"
    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(60))
    fator_base: Mapped[float] = mapped_column(Float)
    franquia_padrao: Mapped[float] = mapped_column(Float)
    propostas_rel = relationship("PropostaCobertura", back_populates="cobertura")

class Proposta(Base):
    __tablename__ = "propostas"
    id: Mapped[int] = mapped_column(primary_key=True)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("clientes.id"))
    veiculo_id: Mapped[int] = mapped_column(ForeignKey("veiculos.id"))
    status: Mapped[str] = mapped_column(String(20))
    premio_total: Mapped[float] = mapped_column(Float)
    numero_apolice: Mapped[str | None] = mapped_column(String(30), unique=True, nullable=True) 
    criado_em: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    cliente = relationship("Cliente", back_populates="propostas")
    veiculo = relationship("Veiculo", back_populates="propostas")
    coberturas = relationship("PropostaCobertura", back_populates="proposta", cascade="all, delete-orphan")

class PropostaCobertura(Base):
    __tablename__ = "propostas_coberturas"
    id: Mapped[int] = mapped_column(primary_key=True)
    proposta_id: Mapped[int] = mapped_column(ForeignKey("propostas.id"))
    cobertura_id: Mapped[int] = mapped_column(ForeignKey("coberturas.id"))
    premio_cobertura: Mapped[float] = mapped_column(Float)
    proposta = relationship("Proposta", back_populates="coberturas")
    cobertura = relationship("Cobertura", back_populates="propostas_rel")

    