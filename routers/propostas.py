from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
import schemas
from database import get_db
from services import proposta_service

router = APIRouter(tags=["propostas"])

@router.post("/propostas", response_model=schemas.PropostaOut)
def criar_proposta(payload: schemas.PropostaCreate, db: Session = Depends(get_db)):
    p = proposta_service.calcular_gravar_proposta(db, payload.cliente_id, payload.veiculo_id, payload.coberturas)
    return p

@router.get("/propostas/{proposta_id}", response_model=schemas.PropostaDetalhe)
def obter_proposta(proposta_id: int, db: Session = Depends(get_db)):
    p = proposta_service.detalhar(db, proposta_id)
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

@router.get("/propostas/{proposta_id}/analise.json", response_model=schemas.PropostaDetalhe)
def analisar_json(proposta_id: int, db: Session = Depends(get_db)):
    return obter_proposta(proposta_id, db)

@router.get("/propostas/{proposta_id}/analise", response_class=HTMLResponse)
def analisar_html(proposta_id: int, db: Session = Depends(get_db)):
    p = proposta_service.detalhar(db, proposta_id)
    cob_rows = "".join(
        f"<tr><td>{pc.cobertura_id}</td><td>{pc.cobertura.nome}</td><td>{pc.premio_cobertura:.2f}</td></tr>"
        for pc in p.coberturas
    ) or '<tr><td colspan="3">Nenhuma cobertura.</td></tr>'
    status_class = "status-emitida" if p.status == "emitida" else "status-rascunho"
    apolice = p.numero_apolice or "-"
    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'><title>Análise Proposta #{p.id}</title>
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
</style></head><body>
<h1>Proposta #{p.id}</h1>
<ul>
<li>Status: <span id="status" class="badge {status_class}">{p.status}</span></li>
<li>Número Apólice: <span id="apolice">{apolice}</span></li>
<li>Prêmio Total: <strong>R$ {p.premio_total:.2f}</strong></li>
<li>Coberturas: {len(p.coberturas)}</li>
</ul>
<h3>Detalhe Coberturas</h3>
<table><thead><tr><th>ID</th><th>Nome</th><th>Prêmio (R$)</th></tr></thead><tbody>{cob_rows}</tbody></table>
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
  if(!r.ok){{ document.getElementById('msg').textContent='Erro'; btn.disabled=false; return; }}
  const data=await r.json();
  document.getElementById('status').textContent=data.status;
  document.getElementById('status').className='badge status-emitida';
  document.getElementById('apolice').textContent=data.numero_apolice;
  document.getElementById('msg').textContent=data.mensagem;
}}
</script>
</body></html>"""

@router.post("/propostas/{proposta_id}/emitir", response_model=schemas.PropostaEmitida)
def emitir_proposta(proposta_id: int, db: Session = Depends(get_db)):
    p = proposta_service.emitir(db, proposta_id)
    return {
        "id": p.id,
        "status": p.status,
        "premio_total": p.premio_total,
        "numero_apolice": p.numero_apolice,
        "mensagem": "Proposta emitida com sucesso"
    }

# (Extra) listar propostas para UI (opcional)
@router.get("/propostas", response_model=list[schemas.PropostaOut])
def listar_propostas(db: Session = Depends(get_db)):
    # Leve: retornar todas
    from models import Proposta
    return db.query(Proposta).all()