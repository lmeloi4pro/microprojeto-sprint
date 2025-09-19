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


@app.get("/propostas/{proposta_id}", response_model=schemas.PropostaDetalhe)
def obter_proposta(proposta_id: int, db: Session = Depends(get_db)):
    p = crud.detalhar_proposta(db, proposta_id)
    return {
        "id": p.id,
        "status": p.status,
        "premio_total": p.premio_total,
        "numero_apolice": p.numero_apolice,
        "coberturas": [
            {
                "cobertura_id": pc.cobertura_id,
                "nome": pc.cobertura.nome,
                "premio_cobertura": pc.premio_cobertura
            } for pc in p.coberturas
        ]
    }

# endpoint JSON puro (opcional)
@app.get("/propostas/{proposta_id}/analise.json", response_model=schemas.PropostaDetalhe)
def analisar_proposta_json(proposta_id: int, db: Session = Depends(get_db)):
    return obter_proposta(proposta_id, db)

# SUBSTITUIR o antigo /propostas/{id}/analise (JSON) por este HTML
from fastapi.responses import HTMLResponse  # garantir import

@app.get("/propostas/{proposta_id}/analise", response_class=HTMLResponse)
def analisar_proposta_html(proposta_id: int, db: Session = Depends(get_db)):
    p = crud.detalhar_proposta(db, proposta_id)
    cob_rows = "".join(
        f"<tr><td>{pc.cobertura_id}</td><td>{pc.cobertura.nome}</td><td>{pc.premio_cobertura:.2f}</td></tr>"
        for pc in p.coberturas
    ) or '<tr><td colspan="3">Nenhuma cobertura.</td></tr>'
    status_class = "status-emitida" if p.status == "emitida" else "status-rascunho"
    apolice = p.numero_apolice or "-"
    return f"""
<!DOCTYPE html><html lang="pt-BR"><head>
<meta charset="utf-8"/><title>Análise Proposta #{p.id}</title>
<style>
body{{font-family:Arial;margin:20px;max-width:880px}}
table{{border-collapse:collapse;width:100%;margin-top:10px}}
th,td{{border:1px solid #ccc;padding:6px 8px;font-size:14px}}
th{{background:#f2f2f2}}
.badge{{display:inline-block;padding:4px 10px;border-radius:14px;font-size:12px;font-weight:bold}}
.status-rascunho{{background:#ffecb3;color:#8a6d00}}
.status-emitida{{background:#c8e6c9;color:#256029}}
button{{padding:8px 16px;cursor:pointer;margin-right:8px}}
#msg{{margin-top:14px;font-weight:bold}}
footer{{margin-top:40px;font-size:12px;color:#666}}
</style></head><body>
<h1>Proposta #{p.id}</h1>
<ul>
  <li>Status: <span id="status" class="badge {status_class}">{p.status}</span></li>
  <li>Número Apólice: <span id="apolice">{apolice}</span></li>
  <li>Prêmio Total: <strong>R$ {p.premio_total:.2f}</strong></li>
  <li>Coberturas: {len(p.coberturas)}</li>
</ul>
<h3>Detalhe Coberturas</h3>
<table>
<thead><tr><th>ID</th><th>Nome</th><th>Prêmio (R$)</th></tr></thead>
<tbody>{cob_rows}</tbody>
</table>
<div style="margin-top:16px;">
  <button id="btnEmitir" onclick="emitir()" {"disabled" if p.status=='emitida' else ""}>Emitir Proposta</button>
  <button onclick="window.location.href='/'">Voltar</button>
</div>
<div id="msg"></div>
<script>
async function emitir(){{
  const btn=document.getElementById('btnEmitir');
  btn.disabled=true;
  document.getElementById('msg').textContent='Emitindo...';
  const r=await fetch('/propostas/{p.id}/emitir',{{method:'POST'}});
  if(!r.ok){{ document.getElementById('msg').textContent='Erro ao emitir'; btn.disabled=false; return; }}
  const data=await r.json();
  document.getElementById('status').textContent=data.status;
  document.getElementById('status').className='badge status-emitida';
  document.getElementById('apolice').textContent=data.numero_apolice;
  document.getElementById('msg').textContent=data.mensagem+' | Nº Apólice: '+data.numero_apolice;
}}
</script>
<footer>
JSON: <a href="/propostas/{p.id}" target="_blank">/propostas/{p.id}</a> |
Análise JSON: <a href="/propostas/{p.id}/analise.json" target="_blank">/propostas/{p.id}/analise.json</a>
</footer>
</body></html>
"""

@app.post("/propostas/{proposta_id}/emitir", response_model=schemas.PropostaEmitida)
def emitir_proposta(proposta_id: int, db: Session = Depends(get_db)):
    p = crud.emitir_proposta(db, proposta_id)
    return {
        "id": p.id,
        "status": p.status,
        "premio_total": p.premio_total,
        "numero_apolice": p.numero_apolice,
        "mensagem": "Proposta emitida com sucesso"
    }

@app.get("/", response_class=HTMLResponse)
def ui():
    return """
<!DOCTYPE html><html lang="pt-BR"><head>
<meta charset="utf-8"/><title>Seguro - Propostas</title>
<style>
body{font-family:Arial;margin:20px;max-width:1100px}
fieldset{margin-bottom:18px;padding:12px}
label{display:block;margin:6px 0 2px}
input{padding:6px;width:100%;max-width:320px}
button{padding:6px 14px;cursor:pointer;margin-top:6px}
pre{background:#111;color:#0f0;padding:10px;min-height:160px;overflow:auto}
.flex{display:flex;gap:20px;flex-wrap:wrap}
.col{flex:1 1 300px;min-width:260px}
table{border-collapse:collapse;width:100%;margin-top:10px}
th,td{border:1px solid #ccc;padding:6px 8px;font-size:14px;text-align:left}
th{background:#f5f5f5}
.badge{display:inline-block;padding:2px 8px;border-radius:12px;font-size:11px;font-weight:bold}
.status-rascunho{background:#ffecb3;color:#775f00}
.status-emitida{background:#c8e6c9;color:#225c24}
#propostasBox{margin-top:28px}
</style></head><body>
<h1>Simulador de Seguro</h1>
<div class="flex">
  <div class="col">
    <fieldset><legend>Cliente</legend>
      <label>Nome</label><input id="cli_nome"/>
      <label>CPF</label><input id="cli_cpf"/>
      <label>Nascimento AAAA-MM-DD</label><input id="cli_dn"/>
      <button onclick="criarCliente()">Criar Cliente</button>
    </fieldset>
    <button onclick="listarClientes()">Listar Clientes</button>
  </div>
  <div class="col">
    <fieldset><legend>Veículo</legend>
      <label>ID Cliente</label><input id="vei_cliente_id"/>
      <label>Placa</label><input id="vei_placa"/>
      <label>Ano</label><input id="vei_ano"/>
      <label>Modelo</label><input id="vei_modelo"/>
      <label>Uso (particular/app/comercial)</label><input id="vei_uso" value="particular"/>
      <label>Valor Referência</label><input id="vei_valor"/>
      <button onclick="criarVeiculo()">Criar Veículo</button>
    </fieldset>
  </div>
  <div class="col">
    <fieldset><legend>Cobertura</legend>
      <label>Nome</label><input id="cob_nome"/>
      <label>Fator Base (ex 0.10)</label><input id="cob_fator" value="0.10"/>
      <label>Franquia</label><input id="cob_franquia" value="2500"/>
      <button onclick="criarCobertura()">Criar Cobertura</button>
      <button onclick="listarCoberturas()">Listar Coberturas</button>
    </fieldset>
  </div>
</div>

<fieldset><legend>Proposta</legend>
  <label>ID Cliente</label><input id="prop_cliente_id"/>
  <label>ID Veículo</label><input id="prop_veiculo_id"/>
  <label>IDs Coberturas (1,2,...)</label><input id="prop_cobs"/>
  <button onclick="criarProposta()">Gerar Proposta</button>
  <button onclick="listarPropostas()">Listar Propostas</button>
</fieldset>

<h3>Saída Raw (debug)</h3>
<pre id="out"></pre>

<div id="propostasBox">
  <h2>Propostas</h2>
  <div id="propostasArea">(nenhuma listada)</div>
</div>

<script>
const api=(p,opt={})=>fetch(p,{headers:{'Content-Type':'application/json'},...opt});
const out=(o)=>document.getElementById('out').textContent=typeof o==="string"?o:JSON.stringify(o,null,2);

async function criarCliente(){
  const r=await api('/clientes',{method:'POST',body:JSON.stringify({
    nome:cli_nome.value,cpf:cli_cpf.value,data_nascimento:cli_dn.value
  })}); out(await r.json());
}
async function criarVeiculo(){
  const r=await api('/veiculos',{method:'POST',body:JSON.stringify({
    cliente_id:+vei_cliente_id.value,placa:vei_placa.value,ano:+vei_ano.value,
    modelo:vei_modelo.value,uso:vei_uso.value,valor_referencia:+vei_valor.value
  })}); out(await r.json());
}
async function criarCobertura(){
  const r=await api('/coberturas',{method:'POST',body:JSON.stringify({
    nome:cob_nome.value,fator_base:+cob_fator.value,franquia_padrao:+cob_franquia.value
  })}); out(await r.json());
}
async function listarCoberturas(){ out(await (await api('/coberturas')).json()); }
async function listarClientes(){ out(await (await api('/clientes')).json()); }
async function criarProposta(){
  const ids=prop_cobs.value.split(',').map(s=>+s.trim()).filter(n=>!isNaN(n));
  const r=await api('/propostas',{method:'POST',body:JSON.stringify({
    cliente_id:+prop_cliente_id.value,veiculo_id:+prop_veiculo_id.value,coberturas:ids
  })}); out(await r.json()); listarPropostas();
}
async function listarPropostas(){
  const data=await (await api('/propostas')).json();
  if(!Array.isArray(data)||!data.length){
    document.getElementById('propostasArea').innerHTML='<em>Nenhuma proposta.</em>';
    return;
  }
  const rows=data.map(p=>`
    <tr>
      <td>${p.id}</td>
      <td><span class="badge ${p.status==='emitida'?'status-emitida':'status-rascunho'}">${p.status}</span></td>
      <td>R$ ${p.premio_total.toFixed(2)}</td>
      <td>${p.numero_apolice??'-'}</td>
      <td>
        <button onclick="window.open('/propostas/${p.id}/analise','_blank')">Analisar</button>
      </td>
    </tr>`).join('');
  document.getElementById('propostasArea').innerHTML=`
    <table>
      <thead><tr><th>ID</th><th>Status</th><th>Prêmio</th><th>Apólice</th><th>Ações</th></tr></thead>
      <tbody>${rows}</tbody>
    </table>`;
}
</script>
</body></html>
"""