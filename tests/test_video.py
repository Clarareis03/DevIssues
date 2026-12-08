
import unittest
import tempfile
import json

from pathlib import Path
from unittest.mock import patch

import cv2
import numpy as np

from src import video


class TestVideo(unittest.TestCase):

    # ==========================================
    # 1. TESTE DA CLASSIFICAÇÃO DAS MUDANÇAS
    # ==========================================

    def test_classificar_mudancas(self):

        pontuacoes = [
            {"diferenca_media": 5.0},
            {"diferenca_media": 15.0},
            {"diferenca_media": 50.0}
        ]

        resultado = video.classificar_mudancas(pontuacoes)

        self.assertEqual(resultado[0]["classificacao"], "baixa")
        self.assertEqual(resultado[1]["classificacao"], "moderada")
        self.assertEqual(resultado[2]["classificacao"], "alta")

    # ==========================================
    # 2. TESTE DA DETECÇÃO DE MUDANÇAS VISUAIS
    # ==========================================

    def test_detectar_mudancas(self):

        with tempfile.TemporaryDirectory() as pasta:

            pasta = Path(pasta)

            # Cria duas imagens de teste
            imagem1 = np.zeros((180, 320, 3), dtype=np.uint8)
            imagem2 = np.full((180, 320, 3), 255, dtype=np.uint8)

            caminho1 = pasta / "frame1.png"
            caminho2 = pasta / "frame2.png"

            cv2.imwrite(str(caminho1), imagem1)
            cv2.imwrite(str(caminho2), imagem2)

            frames = [
                {"tempo": 0.0, "imagem": str(caminho1)},
                {"tempo": 2.0, "imagem": str(caminho2)}
            ]

            resultado = video.detectar_mudancas(frames)

            self.assertEqual(len(resultado), 1)
            self.assertEqual(resultado[0]["tempo_anterior"], 0.0)
            self.assertEqual(resultado[0]["tempo_atual"], 2.0)
            self.assertGreater(resultado[0]["diferenca_media"], 0)

    # ==========================================
    # 3. TESTE DO PROCESSAMENTO DOS FRAMES
    # ==========================================

    def test_processar_frames(self):

        frames = [
            {
                "tempo": 0.0,
                "imagem": "frame_teste.png"
            }
        ]

        # Simula o retorno do OCR e a identificação do status
        with patch.object(
            video,
            "extrair_texto_ocr",
            return_value="Texto identificado"
        ), patch.object(
            video,
            "extrair_status",
            return_value="FAILED"
        ):

            resultado = video.processar_frames(frames)

        self.assertEqual(len(resultado), 1)
        self.assertEqual(resultado[0]["tempo"], 0.0)
        self.assertEqual(
            resultado[0]["texto_ocr"],
            "FAILED\nTexto identificado"
        )

        self.assertIn("imagem", resultado[0])
        self.assertIn("texto_ocr", resultado[0])

    # ==========================================
    # 4. TESTE DO SALVAMENTO DO JSON
    # ==========================================

    def test_salvar_mudancas(self):

        pontuacoes = [
            {
                "tempo_anterior": 0.0,
                "tempo_atual": 2.0,
                "diferenca_media": 15.0,
                "classificacao": "moderada"
            }
        ]

        with tempfile.TemporaryDirectory() as pasta:

            caminho = Path(pasta) / "mudancas_visuais.json"

            video.salvar_mudancas(
                pontuacoes,
                caminho
            )

            # Verifica se o arquivo foi criado
            self.assertTrue(caminho.exists())

            # Abre e verifica o conteúdo do JSON
            with open(caminho, "r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)

            self.assertEqual(dados["video_id"], "video_01")
            self.assertEqual(len(dados["mudancas"]), 1)
            self.assertEqual(
                dados["mudancas"][0]["classificacao"],
                "moderada"
            )

    # ==========================================
    # 5. TESTE DA CLASSIFICAÇÃO NOS LIMITES
    # ==========================================

    def test_limites_classificacao(self):

        pontuacoes = [
            {"diferenca_media": 9.99},
            {"diferenca_media": 10.0},
            {"diferenca_media": 29.99},
            {"diferenca_media": 30.0}
        ]

        resultado = video.classificar_mudancas(pontuacoes)

        classificacoes = [
            item["classificacao"] for item in resultado
        ]

        self.assertEqual(
            classificacoes,
            ["baixa", "moderada", "moderada", "alta"]
        )


if __name__ == "__main__":
    unittest.main()
