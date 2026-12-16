"""Núcleo do ARA 998 — Internet Interplanetária (rede DTN simulada).

SIMULAÇÃO FICTÍCIA E ROTULADA: os nós (Terra, Marte, repetidores), as
janelas de contato, as taxas e os atrasos de luz são inventados para
estudo. Nada aqui fala com sondas, antenas ou redes reais; não há rede
externa, telemetria nem dependências — só a biblioteca padrão.

Modelo (store-carry-forward, como numa DTN de verdade):

* **Nós** fictícios guardam pacotes (bundles) em custódia até abrir uma
  janela de contato com o próximo salto.
* **Janelas de contato** têm início/fim (segundos desde a referência),
  taxa em bits/s e atraso de luz de um sentido em segundos.
* **Pacotes** têm tamanho em bytes, prioridade (alta/media/baixa),
  instante de criação e TTL (tempo de vida) em segundos.
* **Roteamento dependente do tempo**: para cada pacote, na ordem de
  prioridade, escolhe-se o caminho de chegada mais cedo respeitando
  espera pela janela + tempo de transmissão (bits/taxa, cabendo inteiro
  dentro da janela) + atraso de luz. A transmissão reserva o enlace:
  pacotes seguintes enfileiram atrás dos já reservados na mesma janela.
* Resultado por pacote: ``entregue``, ``expirado`` (havia rota, mas a
  chegada passaria do TTL) ou ``sem_rota`` (nenhuma cadeia de janelas
  leva ao destino), com o livro de custódia salto a salto.
"""

from __future__ import annotations

import heapq
import html
import math

AVISO = (
    "SIMULAÇÃO FICTÍCIA: nós, janelas, taxas e atrasos são inventados "
    "para estudo de DTN. Não é comunicação real com Marte nem com "
    "qualquer sonda ou antena."
)

PRIORIDADES = {"alta": 0, "media": 1, "baixa": 2}

# Cenário fixo da demo: Terra <-> Marte com repetidor lunar e orbitador.
# Tempos em segundos desde a referência fictícia; atraso de luz
# Terra-Marte de 780 s (13 min) é uma ordem de grandeza plausível,
# mas o cenário inteiro é inventado.
REDE_DEMO = {
    "referencia": "t=0 fictício — início do turno da estação (simulação)",
    "nos": [
        "Terra",
        "Repetidor-Lunar",
        "Orbita-Marte",
        "Superficie-Marte",
        "Sonda-Venus",
    ],
    "contatos": [
        {"de": "Terra", "para": "Repetidor-Lunar", "inicio_s": 0,
         "fim_s": 7200, "taxa_bps": 10_000_000, "atraso_luz_s": 1.3},
        {"de": "Repetidor-Lunar", "para": "Orbita-Marte", "inicio_s": 600,
         "fim_s": 6600, "taxa_bps": 2_000_000, "atraso_luz_s": 780},
        {"de": "Terra", "para": "Orbita-Marte", "inicio_s": 2400,
         "fim_s": 3000, "taxa_bps": 256_000, "atraso_luz_s": 780},
        {"de": "Orbita-Marte", "para": "Superficie-Marte", "inicio_s": 1800,
         "fim_s": 9000, "taxa_bps": 5_000_000, "atraso_luz_s": 2},
        {"de": "Superficie-Marte", "para": "Orbita-Marte", "inicio_s": 3600,
         "fim_s": 10800, "taxa_bps": 1_000_000, "atraso_luz_s": 2},
        {"de": "Orbita-Marte", "para": "Terra", "inicio_s": 4200,
         "fim_s": 11400, "taxa_bps": 1_000_000, "atraso_luz_s": 780},
        {"de": "Repetidor-Lunar", "para": "Terra", "inicio_s": 0,
         "fim_s": 7200, "taxa_bps": 10_000_000, "atraso_luz_s": 1.3},
    ],
    "pacotes": [
        {"id": "comando-rover", "origem": "Terra",
         "destino": "Superficie-Marte", "tamanho_bytes": 50_000,
         "prioridade": "alta", "criado_s": 0, "ttl_s": 21600},
        {"id": "mapa-atualizado", "origem": "Terra",
         "destino": "Superficie-Marte", "tamanho_bytes": 2_000_000,
         "prioridade": "media", "criado_s": 0, "ttl_s": 21600},
        {"id": "foto-panoramica", "origem": "Superficie-Marte",
         "destino": "Terra", "tamanho_bytes": 8_000_000,
         "prioridade": "media", "criado_s": 3000, "ttl_s": 21600},
        {"id": "arquivo-gigante", "origem": "Terra",
         "destino": "Superficie-Marte", "tamanho_bytes": 400_000_000,
         "prioridade": "baixa", "criado_s": 0, "ttl_s": 3600},
        {"id": "ola-venus", "origem": "Terra", "destino": "Sonda-Venus",
         "tamanho_bytes": 10_000, "prioridade": "baixa",
         "criado_s": 0, "ttl_s": 86400},
    ],
}

_MAX_NOS = 64
_MAX_CONTATOS = 512
_MAX_PACOTES = 256


def _numero(valor, campo: str) -> float:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ValueError(f"{campo} precisa ser um número")
    if not math.isfinite(valor):
        raise ValueError(f"{campo} precisa ser finito")
    return float(valor)


def validar(rede) -> dict:
    """Valida e normaliza a rede (dict JSON) ou levanta ValueError."""
    if not isinstance(rede, dict):
        raise ValueError("rede precisa ser um objeto JSON")
    nos = rede.get("nos")
    if (not isinstance(nos, list) or not nos or len(nos) > _MAX_NOS
            or any(not isinstance(n, str) or not n.strip() for n in nos)):
        raise ValueError(f"nos: lista de 1 a {_MAX_NOS} nomes não vazios")
    nos = [n.strip() for n in nos]
    if len(set(nos)) != len(nos):
        raise ValueError("nos: nomes duplicados")
    conjunto = set(nos)

    contatos_brutos = rede.get("contatos")
    if not isinstance(contatos_brutos, list) or len(contatos_brutos) > _MAX_CONTATOS:
        raise ValueError(f"contatos: lista de até {_MAX_CONTATOS} janelas")
    contatos = []
    for i, c in enumerate(contatos_brutos):
        if not isinstance(c, dict):
            raise ValueError(f"contatos[{i}] precisa ser um objeto")
        de, para = c.get("de"), c.get("para")
        if de not in conjunto or para not in conjunto:
            raise ValueError(f"contatos[{i}]: de/para precisam ser nós da rede")
        if de == para:
            raise ValueError(f"contatos[{i}]: de e para são o mesmo nó")
        inicio = _numero(c.get("inicio_s"), f"contatos[{i}].inicio_s")
        fim = _numero(c.get("fim_s"), f"contatos[{i}].fim_s")
        taxa = _numero(c.get("taxa_bps"), f"contatos[{i}].taxa_bps")
        atraso = _numero(c.get("atraso_luz_s", 0), f"contatos[{i}].atraso_luz_s")
        if inicio < 0 or fim <= inicio:
            raise ValueError(f"contatos[{i}]: exige 0 <= inicio_s < fim_s")
        if taxa <= 0:
            raise ValueError(f"contatos[{i}].taxa_bps precisa ser > 0")
        if atraso < 0:
            raise ValueError(f"contatos[{i}].atraso_luz_s precisa ser >= 0")
        contatos.append({"de": de, "para": para, "inicio_s": inicio,
                         "fim_s": fim, "taxa_bps": taxa,
                         "atraso_luz_s": atraso})

    pacotes_brutos = rede.get("pacotes", rede.get("bundles"))
    if not isinstance(pacotes_brutos, list) or not pacotes_brutos \
            or len(pacotes_brutos) > _MAX_PACOTES:
        raise ValueError(f"pacotes: lista de 1 a {_MAX_PACOTES} pacotes")
    pacotes, ids = [], set()
    for i, p in enumerate(pacotes_brutos):
        if not isinstance(p, dict):
            raise ValueError(f"pacotes[{i}] precisa ser um objeto")
        pid = p.get("id")
        if not isinstance(pid, str) or not pid.strip():
            raise ValueError(f"pacotes[{i}].id precisa ser texto não vazio")
        pid = pid.strip()
        if pid in ids:
            raise ValueError(f"pacotes: id duplicado {pid!r}")
        ids.add(pid)
        origem, destino = p.get("origem"), p.get("destino")
        if origem not in conjunto or destino not in conjunto:
            raise ValueError(f"pacotes[{i}]: origem/destino precisam ser nós")
        if origem == destino:
            raise ValueError(f"pacotes[{i}]: origem e destino são o mesmo nó")
        tamanho = _numero(p.get("tamanho_bytes"), f"pacotes[{i}].tamanho_bytes")
        criado = _numero(p.get("criado_s", 0), f"pacotes[{i}].criado_s")
        ttl = _numero(p.get("ttl_s"), f"pacotes[{i}].ttl_s")
        prioridade = str(p.get("prioridade", "media")).strip().lower()
        if prioridade not in PRIORIDADES:
            raise ValueError(f"pacotes[{i}].prioridade: alta, media ou baixa")
        if tamanho <= 0 or criado < 0 or ttl <= 0:
            raise ValueError(
                f"pacotes[{i}]: tamanho_bytes e ttl_s > 0, criado_s >= 0")
        pacotes.append({"id": pid, "origem": origem, "destino": destino,
                        "tamanho_bytes": tamanho, "prioridade": prioridade,
                        "criado_s": criado, "ttl_s": ttl})

    referencia = rede.get("referencia", "t=0 (simulação fictícia)")
    if not isinstance(referencia, str):
        raise ValueError("referencia precisa ser texto")
    return {"referencia": referencia, "nos": nos,
            "contatos": contatos, "pacotes": pacotes}


def _slot(contato: dict, reservas: list, pronto_s: float,
          duracao_s: float):
    """Primeiro encaixe livre da transmissão na janela, ou None.

    A transmissão precisa caber inteira na janela e não pode sobrepor
    reservas anteriores do mesmo contato (fila do enlace).
    """
    inicio = max(pronto_s, contato["inicio_s"])
    for ini, fim in sorted(reservas):
        if fim <= inicio:
            continue
        if inicio + duracao_s <= ini:
            break
        inicio = max(inicio, fim)
    if inicio + duracao_s > contato["fim_s"]:
        return None
    return inicio, inicio + duracao_s


def _rotear(pacote: dict, contatos: list, reservas: list):
    """Caminho de chegada mais cedo (Dijkstra dependente do tempo).

    A rede é FIFO (esperar nunca adianta a chegada), então o rótulo de
    chegada mais cedo por nó é definitivo. Devolve (chegada, saltos) ou
    (None, []) se não há cadeia de janelas até o destino.
    """
    origem, destino = pacote["origem"], pacote["destino"]
    bits = pacote["tamanho_bytes"] * 8
    melhor = {origem: pacote["criado_s"]}
    anterior = {}  # nó -> (nó anterior, salto)
    fila = [(pacote["criado_s"], origem)]
    visitados = set()
    while fila:
        tempo, no = heapq.heappop(fila)
        if no in visitados or tempo > melhor.get(no, math.inf):
            continue
        visitados.add(no)
        if no == destino:
            break
        for idx, c in enumerate(contatos):
            if c["de"] != no:
                continue
            duracao = bits / c["taxa_bps"]
            encaixe = _slot(c, reservas[idx], tempo, duracao)
            if encaixe is None:
                continue
            ini_tx, fim_tx = encaixe
            chegada = fim_tx + c["atraso_luz_s"]
            if chegada < melhor.get(c["para"], math.inf):
                melhor[c["para"]] = chegada
                anterior[c["para"]] = (no, {
                    "de": c["de"], "para": c["para"], "contato": idx,
                    "janela_inicio_s": c["inicio_s"],
                    "janela_fim_s": c["fim_s"], "taxa_bps": c["taxa_bps"],
                    "atraso_luz_s": c["atraso_luz_s"],
                    "espera_custodia_s": round(ini_tx - tempo, 3),
                    "inicio_tx_s": round(ini_tx, 3),
                    "fim_tx_s": round(fim_tx, 3),
                    "chegada_s": round(chegada, 3),
                })
                heapq.heappush(fila, (chegada, c["para"]))
    if destino not in melhor:
        return None, []
    saltos, no = [], destino
    while no != origem:
        prev, salto = anterior[no]
        saltos.append(salto)
        no = prev
    saltos.reverse()
    return melhor[destino], saltos


def simular(rede=None) -> dict:
    """Simula a rede (padrão: cenário fictício Terra<->Marte da demo)."""
    rede = validar(REDE_DEMO if rede is None else rede)
    contatos = rede["contatos"]
    reservas: list[list] = [[] for _ in contatos]
    ordem = sorted(rede["pacotes"],
                   key=lambda p: (PRIORIDADES[p["prioridade"]],
                                  p["criado_s"], p["id"]))
    resultados = {}
    for pacote in ordem:
        chegada, saltos = _rotear(pacote, contatos, reservas)
        prazo = pacote["criado_s"] + pacote["ttl_s"]
        base = {
            "id": pacote["id"], "origem": pacote["origem"],
            "destino": pacote["destino"],
            "tamanho_bytes": pacote["tamanho_bytes"],
            "prioridade": pacote["prioridade"],
            "criado_s": pacote["criado_s"], "ttl_s": pacote["ttl_s"],
            "prazo_s": round(prazo, 3),
        }
        if chegada is None:
            resultados[pacote["id"]] = {**base, "status": "sem_rota",
                                        "chegada_s": None, "saltos": []}
        elif chegada > prazo:
            # Havia rota, mas o pacote morreria em custódia antes de
            # chegar: não reserva enlaces (ele expira sem viajar).
            resultados[pacote["id"]] = {
                **base, "status": "expirado",
                "chegada_s": round(chegada, 3),
                "atraso_alem_do_ttl_s": round(chegada - prazo, 3),
                "saltos": saltos,
            }
        else:
            for s in saltos:
                reservas[s["contato"]].append((s["inicio_tx_s"], s["fim_tx_s"]))
            resultados[pacote["id"]] = {
                **base, "status": "entregue",
                "chegada_s": round(chegada, 3),
                "jornada_s": round(chegada - pacote["criado_s"], 3),
                "espera_custodia_s": round(
                    sum(s["espera_custodia_s"] for s in saltos), 3),
                "voo_luz_s": round(sum(s["atraso_luz_s"] for s in saltos), 3),
                "saltos": saltos,
            }
    pacotes = [resultados[p["id"]] for p in rede["pacotes"]]
    resumo = {
        "total": len(pacotes),
        "entregues": sum(1 for p in pacotes if p["status"] == "entregue"),
        "expirados": sum(1 for p in pacotes if p["status"] == "expirado"),
        "sem_rota": sum(1 for p in pacotes if p["status"] == "sem_rota"),
    }
    return {"aviso": AVISO, "simulacao_ficticia": True, "rede": rede,
            "resumo": resumo, "pacotes": pacotes}


def fmt_tempo(segundos: float) -> str:
    """Segundos -> '13 min 02 s' / '2 h 05 min' (determinístico)."""
    total = int(round(segundos))
    if total < 60:
        return f"{total} s"
    if total < 3600:
        return f"{total // 60} min {total % 60:02d} s"
    return f"{total // 3600} h {(total % 3600) // 60:02d} min"


def grafico_svg(resultado=None) -> str:
    """Linha do tempo SVG: janelas de contato e jornada dos pacotes.

    Determinístico byte a byte para o mesmo resultado.
    """
    r = simular() if resultado is None else resultado
    contatos = r["rede"]["contatos"]
    entregues = [p for p in r["pacotes"] if p["status"] == "entregue"]
    t_max = max([c["fim_s"] for c in contatos]
                + [p["chegada_s"] or 0 for p in r["pacotes"]] + [60])
    largura, margem = 960, 210
    area = largura - margem - 30
    altura = 92 + 30 * len(contatos) + 26 + 30 * max(1, len(entregues)) + 44

    def x(t):
        return margem + area * t / t_max

    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}">',
        '<rect width="100%" height="100%" fill="#17202b"/>',
        '<text x="24" y="34" font-family="monospace" font-size="19" '
        'fill="#e8d5b5">ARA 998 — janelas de contato e jornada dos pacotes</text>',
        '<text x="24" y="56" font-family="monospace" font-size="12" '
        'fill="#9fb4c0">simulação fictícia Terra ↔ Marte · eixo em minutos '
        'desde t=0</text>',
    ]
    # grade de tempo a cada 30 min
    passo = 1800
    t = 0
    while t <= t_max:
        partes.append(
            f'<line x1="{x(t):.1f}" y1="70" x2="{x(t):.1f}" '
            f'y2="{altura - 34}" stroke="#2c3a48" stroke-width="1"/>'
            f'<text x="{x(t):.1f}" y="{altura - 16}" font-family="monospace" '
            f'font-size="11" fill="#9fb4c0" text-anchor="middle">'
            f'{t // 60} min</text>')
        t += passo
    y = 84
    for c in contatos:
        rotulo = html.escape(f"{c['de']} → {c['para']}")
        partes.append(
            f'<text x="{margem - 10}" y="{y + 13}" font-family="monospace" '
            f'font-size="11.5" fill="#e8d5b5" text-anchor="end">{rotulo}</text>'
            f'<rect x="{x(c["inicio_s"]):.1f}" y="{y}" '
            f'width="{max(2.0, x(c["fim_s"]) - x(c["inicio_s"])):.1f}" '
            f'height="15" rx="3" fill="#b85c38"/>'
            f'<text x="{x(c["fim_s"]) + 6:.1f}" y="{y + 12}" '
            f'font-family="monospace" font-size="10.5" fill="#9fb4c0">'
            f'atraso de luz {c["atraso_luz_s"]:g} s</text>')
        y += 30
    y += 12
    partes.append(
        f'<text x="24" y="{y}" font-family="monospace" font-size="13" '
        'fill="#57d9c5">pacotes entregues (custódia → voo à velocidade da luz)</text>')
    y += 10
    for p in entregues:
        y += 30
        partes.append(
            f'<text x="{margem - 10}" y="{y - 4}" font-family="monospace" '
            f'font-size="11.5" fill="#e8d5b5" text-anchor="end">'
            f'{html.escape(p["id"])}</text>')
        for s in p["saltos"]:
            partes.append(
                f'<rect x="{x(s["inicio_tx_s"]):.1f}" y="{y - 14}" '
                f'width="{max(2.0, x(s["fim_tx_s"]) - x(s["inicio_tx_s"])):.1f}" '
                f'height="9" fill="#57d9c5"/>'
                f'<line x1="{x(s["fim_tx_s"]):.1f}" y1="{y - 9}" '
                f'x2="{x(s["chegada_s"]):.1f}" y2="{y - 9}" '
                f'stroke="#e8b34b" stroke-width="2" stroke-dasharray="4 3"/>'
                f'<circle cx="{x(s["chegada_s"]):.1f}" cy="{y - 9}" r="3.5" '
                f'fill="#e8b34b"/>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
