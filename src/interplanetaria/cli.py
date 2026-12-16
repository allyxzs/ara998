"""CLI do ARA 998: demo, simular, grafico, serve."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import AVISO, fmt_tempo, grafico_svg, simular
from .server import PORTA_PADRAO, servir


def imprimir_resultado(r: dict) -> None:
    rede, resumo = r["rede"], r["resumo"]
    print("ARA 998 — Internet Interplanetária (estação apontada a Marte)")
    print(AVISO)
    print()
    print(f"referencia: {rede['referencia']}")
    print(f"nos: {', '.join(rede['nos'])}")
    print(f"janelas_de_contato: {len(rede['contatos'])}")
    print()
    for p in r["pacotes"]:
        cab = (f"[{p['status'].upper()}] {p['id']}: {p['origem']} -> "
               f"{p['destino']} · {p['tamanho_bytes']:,.0f} bytes · "
               f"prioridade {p['prioridade']} · criado em "
               f"{fmt_tempo(p['criado_s'])} · TTL {fmt_tempo(p['ttl_s'])}")
        print(cab.replace(",", "."))
        if p["status"] == "sem_rota":
            print("  nenhuma cadeia de janelas de contato leva ao destino; "
                  "o pacote fica em custódia na origem")
        else:
            for s in p["saltos"]:
                print(f"  custódia em {s['de']}: espera "
                      f"{fmt_tempo(s['espera_custodia_s'])} · transmite "
                      f"{fmt_tempo(s['inicio_tx_s'])}–{fmt_tempo(s['fim_tx_s'])} "
                      f"a {s['taxa_bps']:,.0f} bps · voo de luz "
                      f"{fmt_tempo(s['atraso_luz_s'])} · chega a {s['para']} "
                      f"em {fmt_tempo(s['chegada_s'])}".replace(",", "."))
            if p["status"] == "entregue":
                print(f"  entregue em {fmt_tempo(p['chegada_s'])} · jornada "
                      f"{fmt_tempo(p['jornada_s'])} (custódia "
                      f"{fmt_tempo(p['espera_custodia_s'])}, voo de luz "
                      f"{fmt_tempo(p['voo_luz_s'])})")
            else:
                print(f"  expirado: chegaria em {fmt_tempo(p['chegada_s'])}, "
                      f"{fmt_tempo(p['atraso_alem_do_ttl_s'])} além do TTL")
        print()
    print(f"resumo: {resumo['entregues']}/{resumo['total']} entregues, "
          f"{resumo['expirados']} expirados, {resumo['sem_rota']} sem rota")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ara998",
        description=(
            "ARA 998 — Internet Interplanetária. Rede DTN simulada e "
            "rotulada (nós fictícios Terra/Marte, atraso de luz, "
            "store-carry-forward em janelas de contato). "
            "Simulação para estudo: nenhuma comunicação real."
        ),
    )
    parser.add_argument("--version", action="version",
                        version=f"ara998 {__version__}")
    sub = parser.add_subparsers(dest="comando")

    sub.add_parser("demo", help="cenário fictício fixo Terra↔Marte")

    p_sim = sub.add_parser(
        "simular", help="simula a rede de um arquivo JSON (veja exemplo/rede.json)")
    p_sim.add_argument("arquivo", help="JSON com nos, contatos e pacotes")

    p_graf = sub.add_parser("grafico", help="linha do tempo SVG da demo")
    p_graf.add_argument("arquivo", nargs="?",
                        help="arquivo de saída (padrão: stdout)")

    p_serve = sub.add_parser(
        "serve", help=f"estação web em 127.0.0.1:{PORTA_PADRAO}")
    p_serve.add_argument("--porta", type=int, default=PORTA_PADRAO)

    args = parser.parse_args(argv)
    try:
        if args.comando is None:
            parser.print_help()
            return 0
        if args.comando == "demo":
            imprimir_resultado(simular())
        elif args.comando == "simular":
            with open(args.arquivo, encoding="utf-8") as f:
                rede = json.load(f)
            imprimir_resultado(simular(rede))
        elif args.comando == "grafico":
            svg = grafico_svg()
            if args.arquivo:
                with open(args.arquivo, "w", encoding="utf-8") as f:
                    f.write(svg)
            else:
                sys.stdout.write(svg)
        elif args.comando == "serve":
            servir(args.porta)
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
