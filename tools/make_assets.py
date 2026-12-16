#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif desenhados com PIL a partir
da saída REAL de `./bin/ara998 demo` (resumo e tempos parseados na hora).
Cena: estação de comunicação com antena parabólica apontada a Marte.
Simulação fictícia rotulada, como no resto do agente."""
import math
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
FD = "/usr/share/fonts/truetype/dejavu/"


def fonte(nome, tam):
    return ImageFont.truetype(FD + nome, tam)


SERIF_B = lambda t: fonte("DejaVuSerif-Bold.ttf", t)  # noqa: E731
MONO = lambda t: fonte("DejaVuSansMono.ttf", t)  # noqa: E731
MONO_B = lambda t: fonte("DejaVuSansMono-Bold.ttf", t)  # noqa: E731

CEU = (23, 32, 43)
AREIA = (232, 213, 181)
MARTE = (193, 68, 46)
MARTE_ESC = (163, 51, 39)
SINAL = (87, 217, 197)
AMBAR = (232, 179, 75)
CHAO = (93, 64, 48)
CHAO_ESC = (74, 50, 38)
PRATO = (223, 230, 234)
PRATO_ESC = (185, 198, 207)
METAL = (143, 163, 179)
METAL_ESC = (70, 88, 106)


def ler_demo():
    saida = subprocess.run([str(RAIZ / "bin" / "ara998"), "demo"],
                           capture_output=True, text=True, check=True,
                           cwd=RAIZ).stdout
    m = re.search(r"resumo: (\d+)/(\d+) entregues, (\d+) expirados, "
                  r"(\d+) sem rota", saida)
    chegada = re.search(r"\[ENTREGUE\] comando-rover.*?entregue em "
                        r"([\d]+ min [\d]+ s)", saida, re.S)
    if not m or not chegada:
        sys.exit("demo inesperada: sem resumo ou sem comando-rover")
    return {"entregues": m.group(1), "total": m.group(2),
            "expirados": m.group(3), "sem_rota": m.group(4),
            "chegada": chegada.group(1)}


def cena(d, L, A, chao_y, pulso=None, escala=1.0):
    """Céu, Marte, arcos de sinal, prato, chão e prédio da estação."""
    d.rectangle([0, 0, L, A], fill=CEU)
    estrelas = [(90, 52), (240, 96), (420, 40), (560, 120), (700, 58),
                (830, 140), (1010, 44), (1130, 110), (640, 190), (350, 170)]
    for x, y in estrelas:
        x, y = x * L / 1200, y * A / 430
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(223, 233, 239))
    # Marte
    mx, my, mr = L * 0.82, A * 0.27, 62 * escala
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=MARTE)
    d.ellipse([mx - mr * 0.55, my - mr * 0.55, mx - mr * 0.1, my - mr * 0.1],
              fill=MARTE_ESC)
    d.ellipse([mx + mr * 0.25, my + mr * 0.2, mx + mr * 0.55, my + mr * 0.5],
              fill=MARTE_ESC)
    d.text((mx, my + mr + 16 * escala), "M A R T E", font=MONO(int(13 * escala)),
           fill=(232, 161, 132), anchor="mm")
    # alimentador do prato e arcos de sinal
    fx, fy = L * 0.392, A * 0.484
    for dy, largura in ((0, 3), (26, 2), (-26, 2)):
        pontos = []
        for i in range(41):
            t = i / 40
            x = fx + (mx - mr - fx) * t
            y = fy + (my + dy * escala - fy) * t - math.sin(t * math.pi) * 70 * escala
            pontos.append((x, y))
        for i in range(0, 40, 2):  # tracejado
            d.line([pontos[i], pontos[i + 1]], fill=SINAL, width=largura)
    if pulso is not None:
        t = pulso
        x = fx + (mx - mr - fx) * t
        y = fy + (my - fy) * t - math.sin(t * math.pi) * 70 * escala
        r = 8 * escala
        d.ellipse([x - r, y - r, x + r, y + r], fill=SINAL,
                  outline=(255, 255, 255), width=2)
    # chão com mesas
    d.polygon([(0, A), (0, chao_y + 34 * escala), (L * 0.16, chao_y + 34 * escala),
               (L * 0.2, chao_y), (L * 0.47, chao_y), (L * 0.52, chao_y + 28 * escala),
               (L, chao_y + 28 * escala), (L, A)], fill=CHAO)
    d.rectangle([0, A - 32 * escala, L, A], fill=CHAO_ESC)
    # prato parabólico (polígono aproximando a parábola) + pedestal
    # encostado nas costas do prato
    borda = []
    for i in range(31):
        t = i / 30
        x = L * 0.25 + (L * 0.467 - L * 0.25) * t
        y = A * 0.274 + (A * 0.586 - A * 0.274) * t \
            + math.sin(t * math.pi) * 95 * escala
        borda.append((x, y))
    px = borda[15][0] - 18 * escala
    d.polygon([(px - 38 * escala, chao_y + 34 * escala),
               (borda[15][0] - 6 * escala, borda[15][1] - 8 * escala),
               (px + 38 * escala, chao_y + 34 * escala)], fill=METAL)
    d.rectangle([px - 62 * escala, chao_y + 28 * escala,
                 px + 62 * escala, chao_y + 40 * escala], fill=METAL_ESC)
    d.polygon(borda + [(L * 0.467, A * 0.586), (L * 0.25, A * 0.274)],
              fill=PRATO_ESC)
    d.line(borda, fill=METAL, width=max(2, int(4 * escala)))
    for bx, by in (borda[2], borda[15], borda[28]):
        d.line([(bx, by), (fx, fy)], fill=METAL_ESC, width=max(2, int(3 * escala)))
    r = 9 * escala
    d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=AMBAR,
              outline=(122, 90, 23), width=2)
    # prédio da estação com janelas acesas
    bx, by = L * 0.71, chao_y - 38 * escala
    d.rectangle([bx, by, bx + 210 * escala, by + 68 * escala], fill=(51, 66, 79))
    d.rectangle([bx, by - 10 * escala, bx + 210 * escala, by], fill=(35, 45, 56))
    for jx in (20, 62, 152):
        d.rectangle([bx + jx * escala, by + 18 * escala,
                      bx + (jx + 26) * escala, by + 38 * escala],
                    fill=(255, 217, 138))
    d.rectangle([bx + 106 * escala, by + 18 * escala,
                 bx + 132 * escala, by + 68 * escala], fill=(16, 22, 31))
    d.text((bx + 105 * escala, by + 82 * escala), "ESTAÇÃO ARA 998",
           font=MONO(int(11 * escala)), fill=(201, 212, 220), anchor="mm")
    return fx, fy


def print_png(dados):
    L, A = 1200, 750
    img = Image.new("RGB", (L, A), CEU)
    d = ImageDraw.Draw(img)
    cena(d, L, 430, 338)
    # placa de título
    d.rectangle([22, 18, 560, 138], fill=(16, 22, 31), outline=METAL_ESC, width=1)
    d.rectangle([22, 18, 28, 138], fill=MARTE)
    d.text((44, 32), "ARA 998 · Internet Interplanetária",
           font=SERIF_B(25), fill=(243, 230, 200))
    d.text((44, 68), "pacotes guardados e reenviados entre Terra e Marte,",
           font=MONO(13.5), fill=(201, 212, 220))
    d.text((44, 88), "com atraso de luz de minutos (rede DTN simulada)",
           font=MONO(13.5), fill=(201, 212, 220))
    d.rectangle([44, 108, 392, 130], outline=AMBAR, width=1)
    d.text((52, 112), "SIMULAÇÃO FICTÍCIA — SEM COMUNICAÇÃO REAL",
           font=MONO(11.5), fill=AMBAR)
    # livro de custódia
    d.rectangle([0, 430, L, A], fill=(16, 22, 31))
    d.text((36, 452), "LIVRO DE CUSTÓDIA — DEMO TERRA ↔ MARTE",
           font=MONO_B(16), fill=AMBAR)
    etiquetas = [
        ("comando-rover", "Terra → Superfície-Marte · alta",
         f"ENTREGUE em {dados['chegada']}", (30, 107, 87)),
        ("foto-panoramica", "Superfície-Marte → Terra · média",
         "ENTREGUE em 1 h 24 min", (30, 107, 87)),
        ("arquivo-gigante", "Terra → Superfície-Marte · baixa · TTL 1 h",
         "EXPIRADO — 30 s além do TTL", (163, 51, 39)),
        ("ola-venus", "Terra → Sonda-Vênus · sem janela de contato",
         "SEM ROTA — fica em custódia", (122, 90, 23)),
    ]
    y = 492
    for pid, rota, carimbo, cor in etiquetas:
        d.rectangle([36, y, L - 36, y + 52], fill=(239, 227, 200))
        d.rectangle([36, y, 46, y + 52], fill=(184, 92, 56))
        d.ellipse([32, y + 20, 44, y + 32], fill=(16, 22, 31),
                  outline=(184, 92, 56), width=2)
        d.text((64, y + 8), pid, font=MONO_B(16), fill=(43, 33, 24))
        d.text((64, y + 30), rota, font=MONO(12.5), fill=(107, 84, 58))
        d.rectangle([L - 430, y + 11, L - 64, y + 41], outline=cor, width=3)
        d.text(((L - 430 + L - 64) / 2, y + 26), carimbo,
               font=MONO_B(14.5), fill=cor, anchor="mm")
        y += 64
    img.save(RAIZ / "assets" / "print.png")


def demo_gif(dados):
    L, A = 820, 460
    quadros = []
    fases = [
        (0.0, "custódia na Terra: esperando a janela abrir…"),
        (0.35, "transmitindo — o sinal viaja à velocidade da luz"),
        (0.7, "13 min de voo de luz até a órbita de Marte"),
        (1.0, f"comando-rover ENTREGUE em {dados['chegada']}"),
    ]
    for i in range(28):
        f = i / 27
        img = Image.new("RGB", (L, A), CEU)
        d = ImageDraw.Draw(img)
        cena(d, L, A, 338 * A / 430, pulso=min(1.0, f * 1.15), escala=0.72)
        d.rectangle([18, 16, 520, 92], fill=(16, 22, 31), outline=METAL_ESC)
        d.rectangle([18, 16, 23, 92], fill=MARTE)
        d.text((36, 26), "ARA 998 · Internet Interplanetária",
               font=SERIF_B(19), fill=(243, 230, 200))
        d.text((36, 56), "rede DTN simulada — simulação fictícia",
               font=MONO(12), fill=(201, 212, 220))
        texto = fases[0][1]
        for limite, rotulo in fases:
            if f >= limite:
                texto = rotulo
        d.rectangle([18, A - 52, L - 18, A - 16], fill=(239, 227, 200))
        d.rectangle([18, A - 52, 26, A - 16], fill=(184, 92, 56))
        d.text((40, A - 42), texto, font=MONO_B(14.5), fill=(43, 33, 24))
        if f >= 0.96:
            d.rectangle([L - 250, 110, L - 40, 152], outline=(87, 217, 197),
                        width=3)
            d.text((L - 145, 131), "ENTREGUE", font=MONO_B(20),
                   fill=SINAL, anchor="mm")
        quadros.append(img)
    quadros[0].save(RAIZ / "assets" / "demo.gif", save_all=True,
                    append_images=quadros[1:], duration=110, loop=0)


def main():
    dados = ler_demo()
    print_png(dados)
    demo_gif(dados)
    print(f"assets gerados da demo real: {dados}")


if __name__ == "__main__":
    main()
