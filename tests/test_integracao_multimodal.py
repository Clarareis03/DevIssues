"""Testes sem dependências externas: python -m unittest discover -s tests -v"""
import tempfile
import unittest
from pathlib import Path

from src.integracao_multimodal import integrar
from src.relatorio_evidencias import exportar_relatorio


class TestIntegracaoMultimodal(unittest.TestCase):
    def setUp(self):
        self.audio = {"video_id": "video_01", "duracao_segundos": 60.0,
                      "segmentos": [{"inicio": 10.5, "fim": 14.2, "texto": "Erro ao salvar."}]}
        self.video = {"video_id": "video_01", "duracao_segundos": 60.0,
                      "frames": [{"tempo": 12.0, "imagem": "resultados/frames/video_01_frame_001.png",
                                  "texto_ocr": "Erro ao salvar"}]}

    def test_associa_frame_no_intervalo(self):
        dados = integrar(self.audio, self.video)
        self.assertEqual(dados["total_evidencias"], 1)
        self.assertEqual(dados["evidencias"][0]["origem"], "audio_e_video")
        self.assertEqual(dados["evidencias"][0]["frames"][0]["distancia_segundos"], 0)

    def test_sem_frames(self):
        self.video["frames"] = []
        self.assertEqual(integrar(self.audio, self.video)["evidencias"][0]["origem"], "somente_audio")

    def test_sem_falas(self):
        self.audio["segmentos"] = []
        self.assertEqual(integrar(self.audio, self.video)["evidencias"][0]["origem"], "somente_video")

    def test_frame_proximo_ate_tolerancia(self):
        self.video["frames"][0]["tempo"] = 15.0
        self.assertEqual(integrar(self.audio, self.video, 1.0)["evidencias"][0]["origem"], "audio_e_video")

    def test_frame_distante_nao_associado(self):
        self.video["frames"][0]["tempo"] = 30.0
        self.assertEqual(integrar(self.audio, self.video)["total_evidencias"], 2)

    def test_ids_diferentes(self):
        self.video["video_id"] = "outro"
        with self.assertRaisesRegex(ValueError, "video_id diferente"):
            integrar(self.audio, self.video)

    def test_intervalo_invalido(self):
        self.audio["segmentos"][0]["fim"] = 8.0
        with self.assertRaisesRegex(ValueError, "intervalo inválido"):
            integrar(self.audio, self.video)

    def test_exportacao(self):
        dados = integrar(self.audio, self.video)
        with tempfile.TemporaryDirectory() as pasta:
            csv = Path(pasta) / "saida.csv"
            resumo = Path(pasta) / "resumo.json"
            exportar_relatorio(dados, csv, resumo)
            self.assertTrue(csv.exists())
            self.assertIn("Erro ao salvar", csv.read_text(encoding="utf-8-sig"))
            self.assertIn('"quantidade_evidencias": 1', resumo.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
