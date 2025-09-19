from fastapi import FastAPI, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
import models, schemas, crud
from database import Base, engine, get_db

app = FastAPI(title="Seguro API")

@app.on_event("startup")
def init():
    Base.metadata.create_all(bind=engine)

# Página simples para inserir dados (clientes, veículos, coberturas e gerar proposta)
@app.get("/", response_class=HTMLResponse)
def ui():
    return """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8"/>
<title>Seguro - Propostas</title>
<style>
body{font-family:Arial,Helvetica,sans-serif;margin:20px;max-width:900px}
fieldset{margin-bottom:18px;padding:12px}
label{display:block;margin:6px 0 2px}
input,select{padding:6px;width:100%;max-width:320px}
button{margin-top:8px;padding:8px 14px;cursor:pointer}
pre{background:#111;color:#0f0;padding:10px;overflow:auto;max-height:260px}
.flex{display:flex;gap:24px;flex-wrap:wrap}
.col{flex:1 1 260px;min-width:260px}
h1{margin-top:0}
small{color:#666}
</style>
</head>
<body>
<h1>Simulador / Propostas de Seguro</h1>

<div class="flex">
  <div class="col">
    <fieldset>
      <legend>Cliente</legend>
      <label>Nome</label><input id="cli_nome" />
      <label>CPF</label><input id="cli_cpf" />
      <label>Data Nascimento (AAAA-MM-DD)</label><input id="cli_dn" placeholder="1990-05-12"/>
      <button onclick="criarCliente()">Criar Cliente</button>
      <small id="cli_result"></small>
    </fieldset>
  </div>

  <div class="col">
    <fieldset>
      <legend>Veículo</legend>
      <label>ID Cliente</label><input id="vei_cliente_id"/>
      <label>Placa</label><input id="vei_placa"/>
      <label>Ano</label><input id="vei_ano" />
      <label>Modelo</label><input id="vei_modelo" />
      <label>Uso (particular/app/comercial)</label><input id="vei_uso" value="particular"/>
      <label>Valor Referência</label><input id="vei_valor" />
      <button onclick="criarVeiculo()">Criar Veículo</button>
      <small id="vei_result"></small>
    </fieldset>
  </div>

  <div class="col">
    <fieldset>
      <legend>Cobertura</legend>
      <label>Nome</label><input id="cob_nome" />
      <label>Fator Base (ex 0.10)</label><input id="cob_fator" value="0.10"/>
      <label>Franquia Padrão</label><input id="cob_franquia" value="2500"/>
      <button onclick="criarCobertura()">Criar Cobertura</button>
      <small id="cob_result"></small><br/>
      <button onclick="listarCoberturas()">Listar Coberturas</button>
    </fieldset>
  </div>
</div>

<fieldset>
  <legend>Gerar Proposta</legend>
  <label>ID Cliente</label><input id="prop_cliente_id"/>
  <label>ID Veículo</label><input id="prop_veiculo_id"/>
  <label>IDs Coberturas (separados por vírgula)</label><input id="prop_cobs" placeholder="1,2"/>
  <button onclick="criarProposta()">Gerar Proposta</button>
</fieldset>

<button onclick="listarClientes()">Listar Clientes</button>
<button onclick="listarCoberturas()">Listar Coberturas</button>

<h3>Saída</h3>
<pre id="out"></pre>

<script>
const api = (p, opt={}) => fetch(p, {headers:{'Content-Type':'application/json'}, ...opt});

function print(obj){ document.getElementById('out').textContent = (typeof obj==='string'?obj:JSON.stringify(obj,null,2)); }

async function criarCliente(){
  const payload = {
    nome: document.getElementById('cli_nome').value,
    cpf: document.getElementById('cli_cpf').value,
    data_nascimento: document.getElementById('cli_dn').value
  };
  const r = await api('/clientes',{method:'POST', body: JSON.stringify(payload)});
  print(await r.json());
}

async function criarVeiculo(){
  const payload = {
    cliente_id: Number(document.getElementById('vei_cliente_id').value),
    placa: document.getElementById('vei_placa').value,
    ano: Number(document.getElementById('vei_ano').value),
    modelo: document.getElementById('vei_modelo').value,
    uso: document.getElementById('vei_uso').value,
    valor_referencia: Number(document.getElementById('vei_valor').value)
  };
  const r = await api('/veiculos',{method:'POST', body: JSON.stringify(payload)});
  print(await r.json());
}

async function criarCobertura(){
  const payload = {
    nome: document.getElementById('cob_nome').value,
    fator_base: Number(document.getElementById('cob_fator').value),
    franquia_padrao: Number(document.getElementById('cob_franquia').value)
  };
  const r = await api('/coberturas',{method:'POST', body: JSON.stringify(payload)});
  print(await r.json());
}

async function listarCoberturas(){
  const r = await api('/coberturas');
  print(await r.json());
}

async function listarClientes(){
  const r = await api('/clientes');
  print(await r.json());
}

async function criarProposta(){
  const cobs = document.getElementById('prop_cobs').value.split(',').map(s=>Number(s.trim())).filter(n=>!isNaN(n));
  const payload = {
    cliente_id: Number(document.getElementById('prop_cliente_id').value),
    veiculo_id: Number(document.getElementById('prop_veiculo_id').value),
    coberturas: cobs
  };
  const r = await api('/propostas',{method:'POST', body: JSON.stringify(payload)});
  print(await r.json());
}
</script>
</body>
</html>
"""

@app.post("/clientes", response_model=schemas.ClienteOut)
def criar_cliente(payload: schemas.ClienteCreate, db: Session = Depends(get_db)):
    return crud.criar_cliente(db, **payload.model_dump())

@app.get("/clientes", response_model=list[schemas.ClienteOut])
def listar_clientes(db: Session = Depends(get_db)):
    return crud.listar_clientes(db)

@app.post("/veiculos", response_model=schemas.VeiculoOut)
def criar_veiculo(payload: schemas.VeiculoCreate, db: Session = Depends(get_db)):
    return crud.criar_veiculo(db, **payload.model_dump())

@app.post("/coberturas", response_model=schemas.CoberturaOut)
def criar_cobertura(payload: schemas.CoberturaCreate, db: Session = Depends(get_db)):
    return crud.criar_cobertura(db, **payload.model_dump())

@app.get("/coberturas", response_model=list[schemas.CoberturaOut])
def listar_coberturas(db: Session = Depends(get_db)):
    return crud.listar_coberturas(db)

@app.post("/propostas", response_model=schemas.PropostaOut)
def criar_proposta(payload: schemas.PropostaCreate, db: Session = Depends(get_db)):
    return crud.criar_proposta(db, payload.cliente_id, payload.veiculo_id, payload.coberturas)

@app.get("/health")
def health():
    return {"ok": True}