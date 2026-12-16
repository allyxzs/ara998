# ARA 998 — Internet Interplanetária

![demo](assets/demo.gif)

![logo](assets/logo.svg)

> **A antena aponta para Marte, mas a luz leva minutos.** Os pacotes
> viajam de salto em salto, guardados em custódia até abrir a próxima
> janela de contato — store-carry-forward, como numa rede DTN de verdade.

⚠️ **Simulação fictícia e rotulada.** Os nós (Terra, Repetidor-Lunar,
Orbita-Marte, Superficie-Marte, Sonda-Venus), as janelas de contato, as
taxas e os atrasos de luz são inventados para estudo de redes tolerantes
a atraso (DTN). Nada aqui fala com sondas, antenas ou redes reais; não
há rede externa, CDN nem telemetria. Tudo roda só nesta máquina, em
`127.0.0.1:9980`, com a biblioteca padrão do Python e zero dependências.

## O que faz

Você descreve uma rede interplanetária de brinquedo — nós, janelas de
contato e pacotes — e o ARA 998 simula a jornada de cada pacote:

- **Nós fictícios** guardam pacotes (bundles) em custódia até abrir uma
  janela com o próximo salto.
- **Janelas de contato** têm início/fim (segundos desde a referência),
  taxa em bits/s e atraso de luz de um sentido em segundos (na demo,
  Terra↔Marte leva 780 s = 13 min de voo de luz).
- **Pacotes** têm tamanho em bytes, prioridade (`alta`/`media`/`baixa`),
  instante de criação e TTL (tempo de vida).
- **Roteamento dependente do tempo**: na ordem de prioridade, cada
  pacote segue o caminho de **chegada mais cedo**, respeitando espera
  pela janela + tempo de transmissão (a transmissão precisa caber
  inteira na janela) + atraso de luz. Transmitir reserva o enlace:
  pacotes seguintes enfileiram atrás dos já reservados, e prioridade
  alta fura a fila.
- Resultado por pacote: **entregue**, **expirado** (havia rota, mas a
  chegada passaria do TTL — ele morre em custódia e não reserva enlace)
  ou **sem rota** (nenhuma cadeia de janelas leva ao destino), sempre
  com o **livro de custódia** salto a salto: espera, transmissão e voo.

A interface web é a **estação de comunicação**: céu noturno de deserto,
antena parabólica sobre pedestal apontada ao disco vermelho de Marte,
arcos de sinal tracejados, prédio da estação com janelas acesas e, em
baixo, o console de transmissão (monte um pacote e junte-o à fila) com
as etiquetas do livro de custódia carimbadas ENTREGUE / EXPIRADO /
SEM ROTA.

## Exemplo conferido (saída real da demo)

`./bin/ara998 demo` — cenário fictício fixo Terra↔Marte, determinístico
e offline:

```text
ARA 998 — Internet Interplanetária (estação apontada a Marte)
SIMULAÇÃO FICTÍCIA: nós, janelas, taxas e atrasos são inventados para estudo de DTN. Não é comunicação real com Marte nem com qualquer sonda ou antena.

referencia: t=0 fictício — início do turno da estação (simulação)
nos: Terra, Repetidor-Lunar, Orbita-Marte, Superficie-Marte, Sonda-Venus
janelas_de_contato: 7

[ENTREGUE] comando-rover: Terra -> Superficie-Marte · 50.000 bytes · prioridade alta · criado em 0 s · TTL 6 h 00 min
  custódia em Terra: espera 0 s · transmite 0 s–0 s a 10.000.000 bps · voo de luz 1 s · chega a Repetidor-Lunar em 1 s
  custódia em Repetidor-Lunar: espera 9 min 59 s · transmite 10 min 00 s–10 min 00 s a 2.000.000 bps · voo de luz 13 min 00 s · chega a Orbita-Marte em 23 min 00 s
  custódia em Orbita-Marte: espera 7 min 00 s · transmite 30 min 00 s–30 min 00 s a 5.000.000 bps · voo de luz 2 s · chega a Superficie-Marte em 30 min 02 s
  entregue em 30 min 02 s · jornada 30 min 02 s (custódia 16 min 58 s, voo de luz 13 min 03 s)

[ENTREGUE] mapa-atualizado: Terra -> Superficie-Marte · 2.000.000 bytes · prioridade media · criado em 0 s · TTL 6 h 00 min
  custódia em Terra: espera 0 s · transmite 0 s–2 s a 10.000.000 bps · voo de luz 1 s · chega a Repetidor-Lunar em 3 s
  custódia em Repetidor-Lunar: espera 9 min 57 s · transmite 10 min 00 s–10 min 08 s a 2.000.000 bps · voo de luz 13 min 00 s · chega a Orbita-Marte em 23 min 08 s
  custódia em Orbita-Marte: espera 6 min 52 s · transmite 30 min 00 s–30 min 03 s a 5.000.000 bps · voo de luz 2 s · chega a Superficie-Marte em 30 min 05 s
  entregue em 30 min 05 s · jornada 30 min 05 s (custódia 16 min 49 s, voo de luz 13 min 03 s)

[ENTREGUE] foto-panoramica: Superficie-Marte -> Terra · 8.000.000 bytes · prioridade media · criado em 50 min 00 s · TTL 6 h 00 min
  custódia em Superficie-Marte: espera 10 min 00 s · transmite 1 h 00 min–1 h 01 min a 1.000.000 bps · voo de luz 2 s · chega a Orbita-Marte em 1 h 01 min
  custódia em Orbita-Marte: espera 8 min 54 s · transmite 1 h 10 min–1 h 11 min a 1.000.000 bps · voo de luz 13 min 00 s · chega a Terra em 1 h 24 min
  entregue em 1 h 24 min · jornada 34 min 04 s (custódia 18 min 54 s, voo de luz 13 min 02 s)

[EXPIRADO] arquivo-gigante: Terra -> Superficie-Marte · 400.000.000 bytes · prioridade baixa · criado em 0 s · TTL 1 h 00 min
  custódia em Terra: espera 2 s · transmite 2 s–5 min 22 s a 10.000.000 bps · voo de luz 1 s · chega a Repetidor-Lunar em 5 min 23 s
  custódia em Repetidor-Lunar: espera 4 min 45 s · transmite 10 min 08 s–36 min 48 s a 2.000.000 bps · voo de luz 13 min 00 s · chega a Orbita-Marte em 49 min 48 s
  custódia em Orbita-Marte: espera 0 s · transmite 49 min 48 s–1 h 00 min a 5.000.000 bps · voo de luz 2 s · chega a Superficie-Marte em 1 h 00 min
  expirado: chegaria em 1 h 00 min, 30 s além do TTL

[SEM_ROTA] ola-venus: Terra -> Sonda-Venus · 10.000 bytes · prioridade baixa · criado em 0 s · TTL 24 h 00 min
  nenhuma cadeia de janelas de contato leva ao destino; o pacote fica em custódia na origem

resumo: 3/5 entregues, 1 expirados, 1 sem rota
```

![print da estação](assets/print.png)

Linha do tempo gerada pelo próprio código (`./bin/ara998 grafico`):
janelas de contato e a jornada dos pacotes entregues.

![gráfico](assets/grafico.svg)

## Como rodar

Requer Python 3.12+ (só biblioteca padrão).

```sh
./bin/ara998 demo                        # cenário fictício Terra↔Marte
./bin/ara998 simular exemplo/rede.json   # sua rede em JSON
./bin/ara998 grafico assets/grafico.svg  # linha do tempo SVG da demo
./bin/ara998 serve                       # estação em http://127.0.0.1:9980
./bin/ara998 --version
./bin/ara998 --help
```

Ou via `make`: `make demo`, `make serve`, `make test`, `make check`
(testes + gráfico byte a byte + demo + exemplo), `make assets`
(regenera print/GIF com PIL a partir da saída real da demo).

### Formato da rede (JSON)

Veja [`exemplo/rede.json`](exemplo/rede.json) — é o mesmo cenário da
demo. Tempos em segundos desde a referência:

```json
{
  "referencia": "t=0 fictício (simulação)",
  "nos": ["Terra", "Orbita-Marte"],
  "contatos": [
    {"de": "Terra", "para": "Orbita-Marte", "inicio_s": 0, "fim_s": 3600,
     "taxa_bps": 2000000, "atraso_luz_s": 780}
  ],
  "pacotes": [
    {"id": "ola-marte", "origem": "Terra", "destino": "Orbita-Marte",
     "tamanho_bytes": 100000, "prioridade": "alta",
     "criado_s": 0, "ttl_s": 21600}
  ]
}
```

## API local

Servidor só em `127.0.0.1:9980` (`./bin/ara998 serve`, `--porta` opcional):

| Rota | Descrição |
|---|---|
| `GET /` | estação de comunicação (página web) |
| `GET /api/health` | `{"ok": true, "agente": "ara998", "porta": 9980}` |
| `GET /api/demo` | simulação do cenário fictício Terra↔Marte em JSON |
| `POST /api/simular` | corpo = rede em JSON (formato acima); devolve resumo, pacotes e livro de custódia por salto |

## Testes

```sh
make test    # python3 -m unittest discover -s tests -v
make check   # testes + grafico com diff byte a byte + demo + exemplo
```

17 testes cobrindo o núcleo (espera por janela, atraso de luz, caminho
mais cedo entre rotas, transmissão que não cabe na janela, TTL,
sem rota, prioridade furando a fila do enlace, expirado sem reservar
enlace, validação), demo/gráfico determinísticos e o servidor
(health, demo, POST válido/inválido e a página da estação).

## Privacidade

Local e privado: o servidor escuta só em `127.0.0.1`, sem rede externa,
sem CDN, sem fontes externas, sem telemetria e sem dependências. Suas
redes e pacotes nunca saem da máquina. E lembre: é uma **simulação
fictícia** para estudo de DTN — nenhuma comunicação real com Marte,
sondas ou antenas.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [`LICENSE`](LICENSE).
