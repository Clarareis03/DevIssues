"""Testes do módulo de áudio. Não precisam do modelo Whisper (a transcrição é simulada)."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from src import audio
from src.integracao_multimodal import validar_entradas

VIDEO = audio.RAIZ / "dados/videos/video_01.mp4"
BRUTOS = [
    {"start": 1.234, "end": 4.8, "text": " Quando clico em salvar aparece um erro."},
    {"start": 5.0, "end": 5.0, "text": "duração zero"},
    {"start": 6.0, "end": 7.0, "text": "   "},
    {"start": 8.0, "end": 9.0, "text": "alucinação", "no_speech_prob": 0.9, "avg_logprob": -1.5},
    {"start": 30.0, "end": 40.0, "text": "Fala que passa do fim do vídeo."},
]


class TestAudio(unittest.TestCase):
    def test_montar_json_contrato_e_limpeza(self):
        d = audio.montar_json("video_01", 33.567, BRUTOS)
        self.assertEqual(list(d), ["video_id", "duracao_segundos", "segmentos"])
        self.assertEqual([s["texto"] for s in d["segmentos"]],
                         ["Quando clico em salvar aparece um erro.", "Fala que passa do fim do vídeo."])
        self.assertEqual(d["segmentos"][0]["inicio"], 1.23)
        self.assertEqual(d["segmentos"][1]["fim"], 33.567)
        self.assertLessEqual(d["segmentos"][1]["fim"], d["duracao_segundos"])

    @unittest.skipUnless(VIDEO.is_file(), "vídeo de exemplo ausente")
    def test_duracao_e_extracao_real(self):
        self.assertAlmostEqual(audio.obter_duracao(VIDEO), 33.567, places=2)
        with tempfile.TemporaryDirectory() as t:
            wav = audio.extrair_audio(VIDEO, Path(t) / "a.wav")
            self.assertGreater(wav.stat().st_size, 10_000)

    @unittest.skipUnless(VIDEO.is_file(), "vídeo de exemplo ausente")
    def test_processar_gera_json_valido_para_integracao(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.object(audio, "transcrever", return_value=BRUTOS):
            saida = Path(t) / "transcricao_audio.json"
            dados = audio.processar(VIDEO, saida)
            lido = json.loads(saida.read_text(encoding="utf-8"))
        self.assertEqual(lido, dados)
        self.assertEqual(lido["video_id"], "video_01")
        video = {"video_id": "video_01", "duracao_segundos": lido["duracao_segundos"], "frames": []}
        validar_entradas(lido, video)  # validador da Clara

    def test_video_inexistente(self):
        with self.assertRaises(FileNotFoundError):
            audio.processar("dados/videos/nao_existe.mp4")


if __name__ == "__main__":
    unittest.main()