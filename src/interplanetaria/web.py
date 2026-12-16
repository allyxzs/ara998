"""Página web do ARA 998: estação de comunicação com antena parabólica
apontada a Marte — céu noturno de deserto, prato sobre pedestal, arcos
de sinal até o disco vermelho e, embaixo, o console da estação com o
livro de custódia dos pacotes. Sem CDN, sem fontes externas."""

PAGINA_HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 998 — Internet Interplanetária · estação apontada a Marte</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; background:#10161f; color:#e8d5b5;
         font-family: Georgia, 'Times New Roman', serif; }
  .cena { position:relative; background:#17202b; border-bottom:6px solid #0b0f14; }
  .cena svg { display:block; width:100%; height:auto; }
  .placa { position:absolute; top:18px; left:22px; max-width:520px;
           background:rgba(16,22,31,.82); border:1px solid #46586a;
           border-left:6px solid #c1442e; padding:12px 16px; }
  .placa h1 { margin:0 0 4px; font-size:26px; letter-spacing:.5px; color:#f3e6c8; }
  .placa p { margin:0; font-size:14px; line-height:1.45; color:#c9d4dc; }
  .placa .selo { display:inline-block; margin-top:8px; padding:2px 8px;
           border:1px dashed #e8b34b; color:#e8b34b; font-family:monospace;
           font-size:11.5px; letter-spacing:1px; }
  .arco { stroke:#57d9c5; fill:none; stroke-width:2.5; stroke-dasharray:7 9;
          opacity:.55; }
  .transmitindo .arco { opacity:1; animation: fluxo .7s linear infinite; }
  @keyframes fluxo { to { stroke-dashoffset:-32; } }
  .console { max-width:1080px; margin:26px auto 40px; padding:0 18px; }
  .rack { background:#232d38; border:2px solid #0b0f14; border-radius:6px;
          box-shadow: inset 0 0 0 2px #33424f, 0 10px 24px rgba(0,0,0,.45);
          padding:18px 20px 20px; position:relative; }
  .rack::before, .rack::after { content:""; position:absolute; width:10px;
          height:10px; border-radius:50%; background:#8fa3b3;
          box-shadow: inset 0 -2px 3px rgba(0,0,0,.6); top:10px; }
  .rack::before { left:10px; } .rack::after { right:10px; }
  .rack h2 { margin:0 0 2px; font-family:monospace; font-size:15px;
             letter-spacing:2px; color:#57d9c5; text-transform:uppercase; }
  .rack .sub { margin:0 0 14px; font-size:13.5px; color:#aebfcc; }
  .controles { display:flex; flex-wrap:wrap; gap:14px 20px; align-items:end;
               font-family:monospace; font-size:12.5px; }
  .controles label { display:flex; flex-direction:column; gap:5px; color:#c9d4dc;
                     letter-spacing:.5px; }
  .controles select, .controles input { background:#10161f; color:#f3e6c8;
    border:1px solid #46586a; border-radius:3px; padding:7px 8px;
    font-family:monospace; font-size:13.5px; }
  .controles input[type=number] { width:110px; }
  button { background:#c1442e; color:#fdf3e3; border:2px solid #7e2a1b;
           border-bottom-width:5px; border-radius:4px; padding:10px 18px;
           font-family:monospace; font-size:13.5px; letter-spacing:1px;
           cursor:pointer; }
  button:active { border-bottom-width:2px; transform:translateY(3px); }
  button.secundario { background:#33424f; border-color:#10161f; }
  .lampadas { display:flex; gap:18px; margin-top:14px; font-family:monospace;
              font-size:12px; color:#aebfcc; flex-wrap:wrap; }
  .lampada::before { content:""; display:inline-block; width:10px; height:10px;
    border-radius:50%; margin-right:6px; background:#46586a;
    box-shadow: inset 0 -2px 2px rgba(0,0,0,.5); vertical-align:-1px; }
  .lampada.verde::before { background:#57d9c5; box-shadow:0 0 8px #57d9c5; }
  .lampada.ambar::before { background:#e8b34b; box-shadow:0 0 8px #e8b34b; }
  .lampada.vermelha::before { background:#e0573f; box-shadow:0 0 8px #e0573f; }
  h2.livro { font-family:monospace; letter-spacing:2px; font-size:15px;
             color:#e8b34b; text-transform:uppercase; margin:30px 0 4px; }
  .livro-sub { color:#aebfcc; font-size:13.5px; margin:0 0 14px; }
  .etiqueta { background:#efe3c8; color:#2b2118; border-radius:3px;
    padding:14px 18px 12px; margin:0 0 14px; position:relative;
    box-shadow:0 4px 10px rgba(0,0,0,.4);
    border-left:10px solid #b85c38; font-family:monospace; }
  .etiqueta::before { content:""; position:absolute; left:-4px; top:50%;
    width:12px; height:12px; margin-top:-6px; border-radius:50%;
    background:#10161f; box-shadow: inset 0 0 0 2px #b85c38; }
  .etiqueta .cab { display:flex; justify-content:space-between; gap:12px;
                   flex-wrap:wrap; align-items:baseline; }
  .etiqueta .id { font-weight:bold; font-size:16px; }
  .etiqueta .rota { color:#6b543a; font-size:13px; }
  .carimbo { border:2.5px solid; border-radius:3px; padding:2px 10px;
             font-weight:bold; letter-spacing:2px; transform:rotate(-3deg);
             font-size:13px; }
  .carimbo.entregue { color:#1e6b57; border-color:#1e6b57; }
  .carimbo.expirado { color:#a33327; border-color:#a33327; }
  .carimbo.sem_rota { color:#7a5a17; border-color:#7a5a17; }
  .etiqueta ul { margin:10px 0 4px; padding-left:20px; font-size:13px;
                 line-height:1.65; }
  .etiqueta .fim { font-size:13px; margin-top:6px; color:#4c3a26; }
  .trilho { height:10px; background:#d8c69c; border-radius:5px; margin-top:10px;
            position:relative; overflow:hidden; }
  .trilho .trecho { position:absolute; top:0; height:100%; }
  .trecho.tx { background:#1e8a73; }
  .trecho.voo { background:repeating-linear-gradient(45deg,#e8b34b 0 6px,#d8a13a 6px 12px); }
  footer { max-width:1080px; margin:0 auto 34px; padding:0 18px;
           color:#8fa3b3; font-size:13px; line-height:1.6; }
  footer code { color:#c9d4dc; }
  @media (max-width:640px){ .placa{position:static;max-width:none} }
</style>
</head>
<body>
<header class="cena" id="cena">
  <svg viewBox="0 0 1200 430" role="img"
       aria-label="Antena parabólica da estação apontada para Marte">
    <rect width="1200" height="430" fill="#17202b"/>
    <g fill="#dfe9ef">
      <circle cx="90" cy="52" r="1.8"/><circle cx="240" cy="96" r="1.3"/>
      <circle cx="420" cy="40" r="1.6"/><circle cx="560" cy="120" r="1.2"/>
      <circle cx="700" cy="58" r="1.7"/><circle cx="830" cy="140" r="1.2"/>
      <circle cx="1010" cy="44" r="1.5"/><circle cx="1130" cy="110" r="1.8"/>
      <circle cx="640" cy="190" r="1.1"/><circle cx="350" cy="170" r="1.2"/>
      <circle cx="1080" cy="210" r="1.2"/><circle cx="60" cy="180" r="1.3"/>
    </g>
    <!-- Marte -->
    <circle cx="985" cy="118" r="62" fill="#c1442e"/>
    <circle cx="958" cy="96" r="13" fill="#a33327"/>
    <circle cx="1012" cy="140" r="9" fill="#a33327"/>
    <circle cx="985" cy="152" r="6" fill="#8f2b20"/>
    <path d="M930 84 a62 62 0 0 1 92 -22 a70 70 0 0 0 -92 22z" fill="#e07a52"/>
    <text x="985" y="204" text-anchor="middle" font-family="monospace"
          font-size="13" fill="#e8a184" letter-spacing="3">MARTE</text>
    <!-- arcos de sinal do alimentador até Marte -->
    <path class="arco" d="M470 208 Q 720 60 928 104"/>
    <path class="arco" d="M470 208 Q 730 96 934 128" opacity=".35"/>
    <path class="arco" d="M470 208 Q 710 30 920 82" opacity=".25"/>
    <circle id="pulso" r="6" fill="#57d9c5" cx="470" cy="208" opacity="0"/>
    <!-- chão de deserto com mesas -->
    <path d="M0 430 L0 372 L190 372 L240 338 L560 338 L620 366 L1200 366 L1200 430 Z"
          fill="#5d4030"/>
    <path d="M0 430 L0 398 L1200 398 L1200 430 Z" fill="#4a3226"/>
    <g fill="#6e4c36"><ellipse cx="140" cy="404" rx="46" ry="7"/>
      <ellipse cx="760" cy="412" rx="70" ry="8"/>
      <ellipse cx="1080" cy="404" rx="52" ry="7"/></g>
    <!-- pedestal e prato parabólico -->
    <path d="M372 372 L424 262 L462 372 Z" fill="#8fa3b3"/>
    <path d="M372 372 L424 262 L436 372 Z" fill="#6d8091"/>
    <rect x="350" y="366" width="124" height="12" fill="#46586a"/>
    <path d="M300 118 Q 400 340 560 252 Q 420 176 300 118 Z" fill="#dfe6ea"/>
    <path d="M300 118 Q 400 340 560 252 Q 430 196 322 134 Z" fill="#b9c6cf"/>
    <path d="M300 118 Q 430 196 560 252" fill="none" stroke="#8fa3b3" stroke-width="4"/>
    <line x1="430" y1="196" x2="470" y2="208" stroke="#46586a" stroke-width="5"/>
    <line x1="340" y1="150" x2="470" y2="208" stroke="#46586a" stroke-width="3"/>
    <line x1="520" y1="240" x2="470" y2="208" stroke="#46586a" stroke-width="3"/>
    <circle cx="470" cy="208" r="9" fill="#e8b34b" stroke="#7a5a17" stroke-width="2"/>
    <!-- prédio da estação -->
    <rect x="852" y="300" width="210" height="68" fill="#33424f"/>
    <rect x="852" y="290" width="210" height="12" fill="#232d38"/>
    <g fill="#ffd98a">
      <rect x="872" y="318" width="26" height="20"/>
      <rect x="914" y="318" width="26" height="20"/>
      <rect x="1004" y="318" width="26" height="20"/>
    </g>
    <rect x="958" y="318" width="26" height="50" fill="#10161f"/>
    <circle cx="1052" cy="282" r="5" fill="#e0573f"/>
    <line x1="1052" y1="290" x2="1052" y2="368" stroke="#46586a" stroke-width="3"/>
    <text x="957" y="388" text-anchor="middle" font-family="monospace"
          font-size="11" fill="#c9d4dc" letter-spacing="2">ESTAÇÃO ARA 998</text>
  </svg>
  <div class="placa">
    <h1>ARA 998 · Internet Interplanetária</h1>
    <p>A antena aponta para Marte, mas a luz leva minutos: os pacotes
       viajam de salto em salto, guardados em custódia até abrir a
       próxima janela de contato (store-carry-forward, rede DTN).</p>
    <span class="selo">SIMULAÇÃO FICTÍCIA — NENHUMA COMUNICAÇÃO REAL</span>
  </div>
</header>

<main class="console">
  <section class="rack">
    <h2>Console de transmissão</h2>
    <p class="sub">Monte um pacote e junte-o à fila da rede fictícia
       Terra ↔ Marte. Prioridade alta fura a fila dos enlaces;
       se o TTL vencer antes da chegada, ele expira em custódia.</p>
    <div class="controles">
      <label>origem <select id="origem"></select></label>
      <label>destino <select id="destino"></select></label>
      <label>tamanho (MB) <input id="tamanho" type="number" min="0.001"
             step="0.5" value="3"></label>
      <label>prioridade
        <select id="prioridade">
          <option value="alta">alta</option>
          <option value="media" selected>média</option>
          <option value="baixa">baixa</option>
        </select></label>
      <label>criado em (min) <input id="criado" type="number" min="0"
             step="5" value="0"></label>
      <label>TTL (min) <input id="ttl" type="number" min="1"
             step="10" value="360"></label>
      <button id="enviar" type="button">TRANSMITIR PACOTE</button>
      <button id="demo" type="button" class="secundario">SÓ A DEMO</button>
    </div>
    <div class="lampadas" id="lampadas"></div>
  </section>

  <h2 class="livro">Livro de custódia</h2>
  <p class="livro-sub">Cada etiqueta é um pacote: onde ele esperou guardado,
     quando transmitiu e quanto tempo voou à velocidade da luz.
     Verde = transmissão · listrado âmbar = voo da luz.</p>
  <div id="livro"></div>
</main>

<footer>
  Rede DTN <strong>simulada e rotulada</strong>: nós, janelas, taxas e
  atrasos são fictícios, para estudo — nada aqui fala com sondas ou
  antenas reais. Tudo roda só nesta máquina (<code>127.0.0.1:9980</code>),
  sem rede externa nem telemetria. API: <code>GET /api/health</code>,
  <code>GET /api/demo</code>, <code>POST /api/simular</code> com a rede em JSON.
</footer>

<script>
"use strict";
const $ = (id) => document.getElementById(id);
let redeDemo = null;

function esc(s) {
  return String(s).replace(/[&<>"']/g, (c) =>
    ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
function tempo(s) {
  s = Math.round(s);
  if (s < 60) return s + " s";
  if (s < 3600) return Math.floor(s/60) + " min " + String(s%60).padStart(2,"0") + " s";
  return Math.floor(s/3600) + " h " + String(Math.floor(s%3600/60)).padStart(2,"0") + " min";
}
function renderizar(r) {
  const res = r.resumo;
  $("lampadas").innerHTML =
    '<span class="lampada verde">' + res.entregues + ' entregues</span>' +
    '<span class="lampada vermelha">' + res.expirados + ' expirados (TTL)</span>' +
    '<span class="lampada ambar">' + res.sem_rota + ' sem rota</span>' +
    '<span class="lampada">' + r.rede.contatos.length + ' janelas de contato</span>';
  const tMax = Math.max(60, ...r.rede.contatos.map(c => c.fim_s),
                        ...r.pacotes.map(p => p.chegada_s || 0));
  $("livro").innerHTML = r.pacotes.map((p) => {
    const rotulo = {entregue:"ENTREGUE", expirado:"EXPIRADO",
                    sem_rota:"SEM ROTA"}[p.status];
    let corpo = "";
    if (p.status === "sem_rota") {
      corpo = '<p class="fim">Nenhuma cadeia de janelas leva ao destino — ' +
              'o pacote fica guardado em custódia na origem.</p>';
    } else {
      corpo = "<ul>" + p.saltos.map((s) =>
        "<li>custódia em <b>" + esc(s.de) + "</b>: espera " +
        tempo(s.espera_custodia_s) + " · transmite " + tempo(s.inicio_tx_s) +
        "–" + tempo(s.fim_tx_s) + " · voo de luz " + tempo(s.atraso_luz_s) +
        " · chega a <b>" + esc(s.para) + "</b> em " + tempo(s.chegada_s) +
        "</li>").join("") + "</ul>";
      corpo += p.status === "entregue"
        ? '<p class="fim">Jornada de ' + tempo(p.jornada_s) + " — custódia " +
          tempo(p.espera_custodia_s) + ", voo de luz " + tempo(p.voo_luz_s) +
          ". Entregue em " + tempo(p.chegada_s) + ".</p>"
        : '<p class="fim">Chegaria em ' + tempo(p.chegada_s) + ", " +
          tempo(p.atraso_alem_do_ttl_s) + " além do TTL: expira em custódia.</p>";
      const trechos = p.saltos.map((s) =>
        '<span class="trecho tx" style="left:' + (100*s.inicio_tx_s/tMax) +
        '%;width:' + Math.max(0.6, 100*(s.fim_tx_s-s.inicio_tx_s)/tMax) +
        '%"></span><span class="trecho voo" style="left:' +
        (100*s.fim_tx_s/tMax) + '%;width:' +
        Math.max(0.6, 100*(s.chegada_s-s.fim_tx_s)/tMax) + '%"></span>'
      ).join("");
      corpo += '<div class="trilho">' + trechos + "</div>";
    }
    return '<article class="etiqueta"><div class="cab"><span>' +
      '<span class="id">' + esc(p.id) + '</span> <span class="rota">' +
      esc(p.origem) + " → " + esc(p.destino) + " · " +
      (p.tamanho_bytes/1e6).toLocaleString("pt-BR") + " MB · " +
      esc(p.prioridade) + " · TTL " + tempo(p.ttl_s) + "</span></span>" +
      '<span class="carimbo ' + p.status + '">' + rotulo + "</span></div>" +
      corpo + "</article>";
  }).join("");
}
function pulsar() {
  const cena = $("cena"), pulso = $("pulso");
  cena.classList.add("transmitindo");
  const t0 = performance.now();
  (function passo(t) {
    const f = Math.min(1, (t - t0) / 1400);
    const x = 470 + (928 - 470) * f;
    const y = 208 + (104 - 208) * f - Math.sin(f * Math.PI) * 90;
    pulso.setAttribute("cx", x); pulso.setAttribute("cy", y);
    pulso.setAttribute("opacity", f < 1 ? "1" : "0");
    if (f < 1) requestAnimationFrame(passo);
    else cena.classList.remove("transmitindo");
  })(t0);
}
async function postar(rede) {
  const resp = await fetch("/api/simular", {method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(rede)});
  const dados = await resp.json();
  if (!resp.ok) { alert("Erro: " + (dados.erro || resp.status)); return; }
  pulsar(); renderizar(dados);
}
async function iniciar() {
  const r = await (await fetch("/api/demo")).json();
  redeDemo = r.rede;
  for (const id of ["origem", "destino"]) {
    $(id).innerHTML = redeDemo.nos.map((n) =>
      '<option value="' + esc(n) + '">' + esc(n) + "</option>").join("");
  }
  $("origem").value = "Terra";
  $("destino").value = "Superficie-Marte";
  renderizar(r);
}
$("enviar").addEventListener("click", () => {
  if (!redeDemo) return;
  const rede = JSON.parse(JSON.stringify(redeDemo));
  rede.pacotes = rede.pacotes.filter((p) => p.id !== "meu-pacote");
  rede.pacotes.push({
    id: "meu-pacote", origem: $("origem").value, destino: $("destino").value,
    tamanho_bytes: Math.max(1, Math.round(parseFloat($("tamanho").value) * 1e6)),
    prioridade: $("prioridade").value,
    criado_s: Math.max(0, parseFloat($("criado").value) * 60),
    ttl_s: Math.max(60, parseFloat($("ttl").value) * 60),
  });
  postar(rede);
});
$("demo").addEventListener("click", iniciar);
iniciar();
</script>
</body>
</html>
"""
