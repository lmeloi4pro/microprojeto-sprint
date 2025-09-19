import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from database import Base, get_db
import models  # garante registro das tabelas
from main import app

# Engine de teste (memória compartilhada)
engine_test = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,  # mantém mesma conexão -> preserva tabelas
)

TestingSessionLocal = sessionmaker(bind=engine_test, autocommit=False, autoflush=False)

# Cria tabelas uma vez
Base.metadata.create_all(bind=engine_test)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

# (Opcional) reset leve entre testes limpando dados
@pytest.fixture(autouse=True)
def limpar_tabelas():
    # Apaga todas as linhas (ordem para respeitar FKs simples)
    with engine_test.begin() as conn:
        for tabela in reversed(Base.metadata.sorted_tables):
            conn.execute(tabela.delete())

# Helpers
def criar_cliente(nome, cpf, dn):
    r = client.post("/clientes", json={"nome": nome, "cpf": cpf, "data_nascimento": dn})
    assert r.status_code == 200, r.text
    return r.json()["id"]

def criar_veiculo(cliente_id, placa, valor=100000, uso="particular"):
    r = client.post("/veiculos", json={
        "cliente_id": cliente_id,
        "placa": placa,
        "ano": 2024,
        "modelo": "Modelo X",
        "uso": uso,
        "valor_referencia": valor
    })
    assert r.status_code == 200, r.text
    return r.json()["id"]

def criar_cobertura(nome, fator, franquia):
    r = client.post("/coberturas", json={
        "nome": nome,
        "fator_base": fator,
        "franquia_padrao": franquia
    })
    assert r.status_code == 200, r.text
    return r.json()["id"]

# Testes

def test_extremo_muitos_fatores_coberturas_e_calculo_premio():
    cli_id = criar_cliente("Stress", "00011122233", "1990-01-01")
    vei_id = criar_veiculo(cli_id, "STRES01", valor=500000)
    fatores = [0.01 * i for i in range(1, 11)]
    cob_ids = [criar_cobertura(f"Cob {i}", f, 1000) for i, f in enumerate(fatores, start=1)]
    r = client.post("/propostas", json={
        "cliente_id": cli_id,
        "veiculo_id": vei_id,
        "coberturas": cob_ids
    })
    assert r.status_code == 200, r.text
    data = r.json()
    base = 500000 * 0.04
    esperado = base + sum(base * f for f in fatores)
    assert abs(data["premio_total"] - round(esperado, 2)) < 0.01

def test_extremo_cobertura_inexistente():
    cli_id = criar_cliente("Cliente X", "12345678901", "1988-05-10")
    vei_id = criar_veiculo(cli_id, "AAA9B88")
    cob_ok = criar_cobertura("Basica", 0.05, 1500)
    r = client.post("/propostas", json={
        "cliente_id": cli_id,
        "veiculo_id": vei_id,
        "coberturas": [cob_ok, 9999]
    })
    assert r.status_code == 404
    assert "Cobertura" in r.text

def test_extremo_veiculo_de_outro_cliente():
    cli_a = criar_cliente("Cliente A", "22233344455", "1985-07-07")
    cli_b = criar_cliente("Cliente B", "33344455566", "1982-09-09")
    vei_a = criar_veiculo(cli_a, "CRS1A23")
    cob = criar_cobertura("Colisao", 0.10, 2000)
    r = client.post("/propostas", json={
        "cliente_id": cli_b,
        "veiculo_id": vei_a,
        "coberturas": [cob]
    })
    assert r.status_code == 400
    assert "Veículo não pertence ao cliente" in r.text