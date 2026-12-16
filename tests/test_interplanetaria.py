import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from interplanetaria.core import fmt_tempo, grafico_svg, simular, validar
from interplanetaria.server import criar_servidor


def rede_simples(pacotes, contatos=None, nos=("A", "B", "C")):
    return {
        "nos": list(nos),
        "contatos": contatos if contatos is not None else [
            {"de": "A", "para": "B", "inicio_s": 100, "fim_s": 1000,
             "taxa_bps": 8000, "atraso_luz_s": 10},
            {"de": "B", "para": "C", "inicio_s": 0, "fim_s": 2000,
             "taxa_bps": 8000, "atraso_luz_s": 20},
        ],
        "pacotes": pacotes,
    }


def pacote(pid="p1", origem="A", destino="C", tamanho=1000,
           prioridade="media", criado=0, ttl=10000):
    return {"id": pid, "origem": origem, "destino": destino,
            "tamanho_bytes": tamanho, "prioridade": prioridade,
            "criado_s": criado, "ttl_s": ttl}


class TestNucleo(unittest.TestCase):
    def test_demo_resultado_fixo(self):
        r = simular()
        self.assertTrue(r["simulacao_ficticia"])
        self.assertEqual(r["resumo"], {"total": 5, "entregues": 3,
                                       "expirados": 1, "sem_rota": 1})
        por_id = {p["id"]: p for p in r["pacotes"]}
        self.assertEqual(por_id["comando-rover"]["status"], "entregue")
        self.assertEqual(por_id["comando-rover"]["chegada_s"], 1802.08)
        self.assertEqual(por_id["arquivo-gigante"]["status"], "expirado")
        self.assertEqual(por_id["arquivo-gigante"]["atraso_alem_do_ttl_s"], 30.2)
        self.assertEqual(por_id["ola-venus"]["status"], "sem_rota")

    def test_demo_deterministica(self):
        self.assertEqual(simular(), simular())

    def test_espera_janela_e_atraso_de_luz(self):
        # 1000 bytes a 8000 bps = 1 s de transmissão por salto.
        # A->B só abre em t=100: transmite 100-101, voo 10 -> B em 111.
        # B->C transmite 111-112, voo 20 -> C em 132.
        r = simular(rede_simples([pacote()]))
        p = r["pacotes"][0]
        self.assertEqual(p["status"], "entregue")
        self.assertEqual(p["chegada_s"], 132.0)
        self.assertEqual(p["espera_custodia_s"], 100.0)
        self.assertEqual(p["voo_luz_s"], 30.0)
        self.assertEqual([s["de"] for s in p["saltos"]], ["A", "B"])

    def test_escolhe_caminho_mais_cedo(self):
        # Direto A->C abre tarde; via B chega antes apesar do salto extra.
        contatos = [
            {"de": "A", "para": "C", "inicio_s": 5000, "fim_s": 9000,
             "taxa_bps": 8000, "atraso_luz_s": 10},
            {"de": "A", "para": "B", "inicio_s": 0, "fim_s": 1000,
             "taxa_bps": 8000, "atraso_luz_s": 10},
            {"de": "B", "para": "C", "inicio_s": 0, "fim_s": 1000,
             "taxa_bps": 8000, "atraso_luz_s": 10},
        ]
        p = simular(rede_simples([pacote()], contatos))["pacotes"][0]
        self.assertEqual(p["chegada_s"], 22.0)
        self.assertEqual(len(p["saltos"]), 2)

    def test_transmissao_precisa_caber_na_janela(self):
        # Janela de 0,5 s não comporta 1 s de transmissão: sem rota.
        contatos = [{"de": "A", "para": "B", "inicio_s": 0, "fim_s": 0.5,
                     "taxa_bps": 8000, "atraso_luz_s": 0}]
        p = simular(rede_simples([pacote(destino="B")], contatos))["pacotes"][0]
        self.assertEqual(p["status"], "sem_rota")

    def test_ttl_expira(self):
        p = simular(rede_simples([pacote(ttl=100)]))["pacotes"][0]
        self.assertEqual(p["status"], "expirado")
        self.assertEqual(p["chegada_s"], 132.0)
        self.assertEqual(p["atraso_alem_do_ttl_s"], 32.0)

    def test_sem_rota_no_isolado(self):
        p = simular(rede_simples([pacote()], contatos=[]))["pacotes"][0]
        self.assertEqual(p["status"], "sem_rota")
        self.assertIsNone(p["chegada_s"])

    def test_prioridade_fura_fila_do_enlace(self):
        # Um único enlace A->B; o pacote de baixa prioridade foi criado
        # antes, mas o de alta reserva primeiro e transmite antes.
        contatos = [{"de": "A", "para": "B", "inicio_s": 0, "fim_s": 1000,
                      "taxa_bps": 8000, "atraso_luz_s": 0}]
        pacotes = [pacote("lento", destino="B", prioridade="baixa"),
                   pacote("urgente", destino="B", prioridade="alta")]
        r = simular(rede_simples(pacotes, contatos))
        por_id = {p["id"]: p for p in r["pacotes"]}
        self.assertEqual(por_id["urgente"]["saltos"][0]["inicio_tx_s"], 0.0)
        self.assertEqual(por_id["lento"]["saltos"][0]["inicio_tx_s"], 1.0)
        self.assertEqual(por_id["lento"]["chegada_s"], 2.0)

    def test_expirado_nao_reserva_enlace(self):
        contatos = [{"de": "A", "para": "B", "inicio_s": 0, "fim_s": 1000,
                      "taxa_bps": 8000, "atraso_luz_s": 100}]
        pacotes = [pacote("morre", destino="B", prioridade="alta", ttl=50),
                   pacote("vive", destino="B", prioridade="baixa", ttl=500)]
        r = simular(rede_simples(pacotes, contatos))
        por_id = {p["id"]: p for p in r["pacotes"]}
        self.assertEqual(por_id["morre"]["status"], "expirado")
        self.assertEqual(por_id["vive"]["saltos"][0]["inicio_tx_s"], 0.0)

    def test_validacao(self):
        with self.assertRaises(ValueError):
            validar({"nos": ["A"], "contatos": [], "pacotes": []})
        with self.assertRaises(ValueError):  # destino desconhecido
            simular(rede_simples([pacote(destino="Z")]))
        with self.assertRaises(ValueError):  # janela invertida
            simular(rede_simples([pacote()], contatos=[
                {"de": "A", "para": "B", "inicio_s": 10, "fim_s": 5,
                 "taxa_bps": 1, "atraso_luz_s": 0}]))
        with self.assertRaises(ValueError):  # id duplicado
            simular(rede_simples([pacote("x"), pacote("x")]))
        with self.assertRaises(ValueError):  # prioridade inválida
            simular(rede_simples([pacote(prioridade="urgentissima")]))

    def test_grafico_deterministico(self):
        svg = grafico_svg()
        self.assertEqual(svg, grafico_svg())
        self.assertIn("<svg", svg)
        self.assertIn("comando-rover", svg)
        self.assertIn("simulação fictícia", svg)

    def test_fmt_tempo(self):
        self.assertEqual(fmt_tempo(45), "45 s")
        self.assertEqual(fmt_tempo(780), "13 min 00 s")
        self.assertEqual(fmt_tempo(5042), "1 h 24 min")


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever,
                                    daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def _get(self, rota):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{rota}", timeout=5) as resp:
            return resp.status, resp.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        dados = json.loads(corpo)
        self.assertTrue(dados["ok"])
        self.assertEqual(dados["agente"], "ara998")
        self.assertEqual(dados["porta"], self.porta)

    def test_demo(self):
        status, corpo = self._get("/api/demo")
        self.assertEqual(status, 200)
        dados = json.loads(corpo)
        self.assertTrue(dados["simulacao_ficticia"])
        self.assertEqual(dados["resumo"]["entregues"], 3)

    def test_post_simular(self):
        rede = rede_simples([pacote()])
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/simular",
            data=json.dumps(rede).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=5) as resp:
            dados = json.loads(resp.read().decode("utf-8"))
        self.assertEqual(dados["pacotes"][0]["chegada_s"], 132.0)

    def test_post_invalido_400(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/simular",
            data=b'{"nos": []}',
            headers={"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req, timeout=5)
        self.assertEqual(ctx.exception.code, 400)

    def test_pagina_estacao(self):
        status, corpo = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("Internet Interplanetária", corpo)
        self.assertIn("SIMULAÇÃO FICTÍCIA", corpo)
        self.assertIn("Livro de custódia", corpo)
        self.assertNotIn("http://cdn", corpo)
        self.assertNotIn("https://", corpo)


if __name__ == "__main__":
    unittest.main()
