def ui_root_html():
    return """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8"/>
<title>Seguro - Portal Simulação</title>
<style>
  body { font-family: Arial, sans-serif; margin:28px; max-width:1100px; }
  h1 { margin-top:0 }
  h2 { margin:34px 0 8px }
  fieldset { border:1px solid #ccc; padding:14px 18px; margin-bottom:18px; border-radius:6px; }
  legend { font-weight:bold; }
  label { display:block; margin:6px 0 2px; font-size:13px; }
  input, select { padding:6px 8px; width:280px; max-width:100%; font-size:14px; }
  button { padding:8px 16px; cursor:pointer; margin-top:10px; }
  .row { display:flex; flex-wrap:wrap; gap:18px; }
  .col { flex:1 1 300px; min-width:260px; }
  .ok { color:#156d17; font-weight:bold; }
  .err { color:#b30000; font-weight:bold; }
  .muted { color:#666; font-size:12px; }
  pre { background:#111; color:#f5f5f5; padding:12px; border-radius:6px; max-height:300px; overflow:auto; font-size:12px; }
  table { border-collapse:collapse; width:100%; font-size:13px; margin-top:8px; }
  th,td { border:1px solid #ddd; padding:6px 8px; text-align:left; }
  th { background:#f3f3f3; }
  .badge { display:inline-block; padding:3px 10px; border-radius:12px; font-size:12px; background:#eee; }
  .section { background:#fafafa; border:1px solid #e0e0e0; border-radius:8px; padding:18px 20px; margin-bottom:26px; }
  .small { font-size:11px; }
  a.action { text-decoration:none; color:#005bbb; }
  .grid2 { display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:14px 28px; }
</style>
</head>
<body>
<h1>Portal de Simulação / Propostas de Seguro</h1>
<p class="muted">Use os formulários abaixo para cadastrar entidades e depois gerar a proposta.</p>

<div class="section">
  <h2>1. Cadastro Rápido</h2>
  <div class="grid2">
    <fieldset>
      <legend>Cliente</legend>
      <form id="formCliente">
        <label>Nome</label><input name="nome" required placeholder="Fulano da Silva">
        <label>CPF</label><input name="cpf" required placeholder="00011122233">
        <label>Data Nascimento</label><input name="data_nascimento" required type="date">
        <button>Salvar Cliente</button>
      </form>
      <div id="outCliente" class="small"></div>
    </fieldset>

    <fieldset>
      <legend>Veículo</legend>
      <form id="formVeiculo">
        <label>Cliente ID</label><input name="cliente_id" required>
        <label>Placa</label><input name="placa" required placeholder="ABC1D23">
        <label>Ano</label><input name="ano" required type="number" value="2024">
        <label>Modelo</label><input name="modelo" required value="Modelo X">
        <label>Uso</label>
        <select name="uso">
          <option value="particular">particular</option>
          <option value="app">app</option>
          <option value="comercial">comercial</option>
        </select>
        <label>Valor Referência (R$)</label><input name="valor_referencia" required type="number" value="100000">
        <button>Salvar Veículo</button>
      </form>
      <div id="outVeiculo" class="small"></div>
    </fieldset>

    <fieldset>
      <legend>Cobertura</legend>
      <form id="formCobertura">
        <label>Nome</label><input name="nome" required placeholder="Colisão">
        <label>Fator Base (ex 0.05)</label><input name="fator_base" required type="number" step="0.001" value="0.05">
        <label>Franquia Padrão (R$)</label><input name="franquia_padrao" required type="number" value="1500">
        <button>Salvar Cobertura</button>
      </form>
      <div id="outCobertura" class="small"></div>
      <div>
        <button id="btnListarCoberturas" type="button">Listar Coberturas</button>
      </div>
      <div id="listaCoberturas"></div>
    </fieldset>
  </div>
</div>

<div class="section">
  <h2>2. Simular / Criar Proposta</h2>
  <form id="formProposta" style="margin-bottom:14px;">
    <div class="row">
      <div class="col">
        <label>Cliente ID</label><input name="cliente_id" id="propCliente" required>
      </div>
      <div class="col">
        <label>Veículo ID</label><input name="veiculo_id" id="propVeiculo" required>
      </div>
      <div class="col">
        <label>Coberturas (IDs separados por vírgula)</label><input name="coberturas" id="propCobs" required placeholder="1,2,3">
      </div>
    </div>
    <button>Gerar Proposta</button>
  </form>
  <div id="outProposta" class="small"></div>
  <pre id="propostaJSON"></pre>
  <div id="linkAnalise"></div>
</div>

<div class="section">
  <h2>3. Healthcheck</h2>
  <button id="btnHealth" type="button">Testar /health</button>
  <span id="outHealth" class="small"></span>
</div>

<script>
async function postJSON(url, payload){
  const r = await fetch(url,{
    method:'POST',
    headers:{'Content-Type':'application/json'},
    body: JSON.stringify(payload)
  });
  let dataText = await r.text();
  let json;
  try { json = JSON.parse(dataText); } catch(e){ json = null; }
  return { ok: r.ok, status: r.status, json, raw: dataText };
}

function fmtOK(ok){ return ok ? '<span class="ok">OK</span>' : '<span class="err">ERRO</span>'; }

document.getElementById('formCliente').addEventListener('submit', async e=>{
  e.preventDefault();
  const f = e.target;
  const payload = {
    nome: f.nome.value.trim(),
    cpf: f.cpf.value.trim(),
    data_nascimento: f.data_nascimento.value
  };
  const out = document.getElementById('outCliente');
  out.innerHTML = 'Enviando...';
  const r = await postJSON('/clientes', payload);
  if(r.ok){
    out.innerHTML = fmtOK(true) + ' Cliente ID=' + r.json.id;
    // preenche campo padrão do veículo e proposta
    document.querySelector('#formVeiculo [name=cliente_id]').value = r.json.id;
    document.getElementById('propCliente').value = r.json.id;
  } else {
    out.innerHTML = fmtOK(false) + ' ' + (r.json?.detail || r.raw);
  }
});

document.getElementById('formVeiculo').addEventListener('submit', async e=>{
  e.preventDefault();
  const f = e.target;
  const payload = {
    cliente_id: Number(f.cliente_id.value),
    placa: f.placa.value.trim(),
    ano: Number(f.ano.value),
    modelo: f.modelo.value.trim(),
    uso: f.uso.value,
    valor_referencia: Number(f.valor_referencia.value)
  };
  const out = document.getElementById('outVeiculo');
  out.innerHTML = 'Enviando...';
  const r = await postJSON('/veiculos', payload);
  if(r.ok){
    out.innerHTML = fmtOK(true) + ' Veículo ID=' + r.json.id;
    document.getElementById('propVeiculo').value = r.json.id;
  } else {
    out.innerHTML = fmtOK(false) + ' ' + (r.json?.detail || r.raw);
  }
});

document.getElementById('formCobertura').addEventListener('submit', async e=>{
  e.preventDefault();
  const f = e.target;
  const payload = {
    nome: f.nome.value.trim(),
    fator_base: Number(f.fator_base.value),
    franquia_padrao: Number(f.franquia_padrao.value)
  };
  const out = document.getElementById('outCobertura');
  out.innerHTML = 'Enviando...';
  const r = await postJSON('/coberturas', payload);
  if(r.ok){
    out.innerHTML = fmtOK(true) + ' Cobertura ID=' + r.json.id;
    // anexa ID ao campo de coberturas
    const propCobs = document.getElementById('propCobs');
    propCobs.value = (propCobs.value ? propCobs.value + ',' : '') + r.json.id;
  } else {
    out.innerHTML = fmtOK(false) + ' ' + (r.json?.detail || r.raw);
  }
});

document.getElementById('btnListarCoberturas').addEventListener('click', async ()=>{
  const div = document.getElementById('listaCoberturas');
  div.innerHTML = 'Carregando...';
  const r = await fetch('/coberturas');
  const txt = await r.text();
  try {
    const arr = JSON.parse(txt);
    if(Array.isArray(arr)){
      if(!arr.length){ div.innerHTML = '<em>Nenhuma cobertura.</em>'; return; }
      div.innerHTML = '<table><thead><tr><th>ID</th><th>Nome</th><th>Fator</th><th>Franquia</th></tr></thead><tbody>' +
        arr.map(c=>`<tr><td>${c.id}</td><td>${c.nome}</td><td>${c.fator_base}</td><td>${c.franquia_padrao}</td></tr>`).join('') +
        '</tbody></table>';
    } else div.textContent = txt;
  } catch(e){
    div.textContent = txt;
  }
});

document.getElementById('formProposta').addEventListener('submit', async e=>{
  e.preventDefault();
  const f = e.target;
  const cobStr = f.coberturas.value.split(',').map(s=>s.trim()).filter(Boolean);
  const payload = {
    cliente_id: Number(f.cliente_id.value),
    veiculo_id: Number(f.veiculo_id.value),
    coberturas: cobStr.map(Number).filter(n=>!isNaN(n))
  };
  const out = document.getElementById('outProposta');
  const pre = document.getElementById('propostaJSON');
  const linkDiv = document.getElementById('linkAnalise');
  out.innerHTML = 'Enviando...';
  pre.textContent = '';
  linkDiv.innerHTML = '';
  const r = await postJSON('/propostas', payload);
  if(r.ok){
    out.innerHTML = fmtOK(true) + ' Proposta criada ID=' + r.json.id;
    pre.textContent = JSON.stringify(r.json, null, 2);
    linkDiv.innerHTML = `<a class="action" target="_blank" href="/propostas/${r.json.id}/analise">Abrir Análise /propostas/${r.json.id}/analise</a>`;
  } else {
    out.innerHTML = fmtOK(false) + ' ' + (r.json?.detail || r.raw);
    pre.textContent = r.raw;
  }
});

document.getElementById('btnHealth').addEventListener('click', async ()=>{
  const span = document.getElementById('outHealth');
  span.textContent = '...';
  try {
    const r = await fetch('/health');
    const js = await r.json();
    span.innerHTML = fmtOK(r.ok) + ' ' + JSON.stringify(js);
  } catch(e){
    span.innerHTML = fmtOK(false) + ' ' + e;
  }
});
</script>
</body>
</html>"""