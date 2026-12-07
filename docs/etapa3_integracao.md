# DevIssues 3.0 — Integração multimodal

**Responsável:** Maria Clara Reis.

A integração recebe JSONs de áudio e vídeo que compartilham `video_id` e `duracao_segundos`, associa os segmentos de fala aos frames pelos timestamps e gera um relatório de evidências. As entradas de exemplo são simuladas, não comprovam bugs reais.

## Contrato

- Áudio (`resultados/transcricao_audio.json`): `video_id`, `duracao_segundos`, `segmentos` (`inicio`, `fim`, `texto`).
- Vídeo (`resultados/evidencias_video.json`): `video_id`, `duracao_segundos`, `frames` (`tempo`, `imagem`, `texto_ocr`).
- Tempos em segundos, caminhos de imagens relativos à raiz do repositório e OCR vazio como `""`.

## Testes e execução

```bash
python -m unittest discover -s tests -v
python -m src.integracao_multimodal
python -m src.relatorio_evidencias
```

**Atenção:** substituir os JSONs simulados pelas saídas reais das integrantes antes de apresentar resultados. A integração não confirma defeitos automaticamente; produz evidências para revisão humana.
