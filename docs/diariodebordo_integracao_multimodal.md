# Diário de bordo — DevIssues 3.0 · Integração multimodal

**Integrante:** Maria Clara Reis  
**Etapa:** Terceira — Análise de áudio e vídeo com módulos Python  
**Responsabilidade:** integração temporal, consolidação de evidências, geração de relatórios, testes e visualização no Streamlit.  
**Período:** dezembro de 2026.

> Este registro descreve implementações e validações observadas no projeto. As evidências são indícios documentais para análise humana, e não diagnóstico automático de defeitos.

---

## Entrada 1 — Definição do contrato de dados

**Problema:** os módulos de áudio e de vídeo seriam desenvolvidos por integrantes diferentes; divergências nos campos e nos timestamps poderiam impedir a integração.

**Ação:** definimos um contrato JSON comum com `video_id`, `duracao_segundos`, `segmentos` (`inicio`, `fim`, `texto`) e `frames` (`tempo`, `imagem`, `texto_ocr`). O código valida os identificadores, o tipo dos campos e os limites de duração.

**Decisão:** timestamps são expressos em **segundos desde o início do vídeo**, inclusive valores decimais; caminhos de imagens são relativos à raiz do repositório; campos sem texto OCR recebem `""`.

**Aprendizado:** estabelecer uma interface de dados antes do desenvolvimento paralelo reduz retrabalho e permite testar a integração com entradas simuladas.

## Entrada 2 — Associação temporal das evidências

**Problema:** uma fala não coincide necessariamente com o instante exato em que um frame é capturado.

**Implementação:** criei `src/integracao_multimodal.py`, que associa os frames dentro do intervalo `[inicio, fim]` de cada fala. Se não houver frame nesse intervalo, escolhe o(s) mais próximo(s), desde que a distância temporal seja de até **2 segundos**, valor configurável. Frames sem fala associada são mantidos como evidências visuais independentes.

**Resultado:** cada registro registra origem (`audio_e_video`, `somente_audio` ou `somente_video`), transcrição, tempo, frames e texto OCR. A classificação final é `evidencia_para_revisao`.

**Aprendizado:** a sincronização multimodal exige explicitar a política de tolerância e preservar eventos sem correspondência, em vez de descartá-los.

## Entrada 3 — Relatórios e testes

**Implementação:** criei `src/relatorio_evidencias.py`, que produz `evidencias_integradas.json`, `relatorio_evidencias.csv` e `resumo_evidencias.json`. Desenvolvi `tests/test_integracao_multimodal.py` com oito casos para associações corretas, entradas inválidas, frames isolados e exportação.

**Validação:** os **8 testes de integração** foram aprovados na execução completa realizada em 08/12/2026.

**Aprendizado:** testar os casos de borda permite separar erros de dados de problemas de integração.

## Entrada 4 — Conexão com o dashboard

**Problema:** os resultados de áudio e vídeo precisavam ser apresentados de forma consultável, preservando as funcionalidades de NLP das etapas anteriores.

**Implementação:** desenvolvi `src/interface_multimodal.py` e adicionei a quinta página no `app.py`: **Análise multimodal**. A tela contém indicadores, gráfico temporal, filtro de evidências, transcrição, OCR, imagens e exportação de JSON e CSV. Há três fontes: **exemplo simulado**, **arquivos reais do repositório** e **upload de dois JSONs**.

**Ajuste visual:** preservei as quebras de linha do OCR e destaquei termos como `FAILED` e `ERROR` como **indícios sujeitos a revisão**, evitando afirmar que o sistema confirmou um defeito. Também atualizei a identificação da etapa na barra lateral.

**Aprendizado:** integrar módulos à interface não significa apenas exibir dados; exige validar fontes, distinguir demonstração de resultados reais e apresentar limitações.

## Entrada 5 — Validação com o vídeo real da equipe

**Entradas:** `resultados/transcricao_audio.json` (Ayra) e `resultados/evidencias_video.json` (Ana Beatriz), ambos do `video_01`, com **33,567 segundos**.

**Resultados confirmados:**

| Indicador | Resultado |
| :--- | ---: |
| Segmentos transcritos | **9** |
| Frames extraídos | **17** |
| Evidências consolidadas | **13** |
| Evidências com áudio e vídeo | **9** |
| Evidências somente visuais | **4** |
| Evidências somente de áudio | **0** |

Todos os **17 caminhos de imagens** foram encontrados no repositório. Os 13 registros foram publicados nos relatórios da pasta `resultados/`.

**Exemplo de associação:** a fala entre **22,8 e 27,7 s** descreve a falha na sexta etapa de um teste de login. Os frames de **24 e 26 s** contêm texto OCR ligado ao teste marcado como `FAILED`. A correlação é um registro de evidência; a interpretação do defeito requer inspeção humana.

## Entrada 6 — Dependências e resolução de erros

**Problema 1:** a suíte de testes apresentou `ModuleNotFoundError: No module named 'cv2'` no ambiente Windows.

**Solução:** instalar `opencv-python` e `pytesseract` no Python utilizado e registrar as bibliotecas em `requirements.txt`.

**Problema 2:** dois testes de áudio falharam com `RuntimeError: ffmpeg não encontrado`, apesar de a biblioteca `openai-whisper` estar instalada.

**Solução:** instalar o executável externo via `winget install --id Gyan.FFmpeg -e`, reiniciar o terminal para reconhecer a alteração de `PATH` e verificar com `ffmpeg -version`.

**Validação final (08/12/2026):** `python -m unittest discover -s tests -v` retornou **Ran 17 tests in 2.918s — OK**.

| Suíte | Aprovados |
| :--- | ---: |
| Áudio — Ayra | **4/4** |
| Vídeo — Ana Beatriz | **5/5** |
| Integração — Maria Clara | **8/8** |
| **Total** | **17/17** |

**Aprendizado:** dependências Python (`pip`) e programas externos (`FFmpeg` e `Tesseract OCR`) precisam ser documentados separadamente. Um teste aprovado comprova o comportamento coberto pelo teste, mas não mede por si só a qualidade geral da transcrição ou do OCR.

---

## Arquivos da minha contribuição

- [`src/integracao_multimodal.py`](../src/integracao_multimodal.py) — validação e alinhamento por tempo.
- [`src/relatorio_evidencias.py`](../src/relatorio_evidencias.py) — exportação.
- [`src/interface_multimodal.py`](../src/interface_multimodal.py) — visualização interativa.
- [`tests/test_integracao_multimodal.py`](../tests/test_integracao_multimodal.py) — oito testes automatizados.
- [`docs/etapa3_integracao.md`](etapa3_integracao.md) — contrato de integração.
- [`resultados/resumo_evidencias.json`](../resultados/resumo_evidencias.json) — métricas reais consolidadas.

**Limitações:** o experimento é demonstrativo, com um vídeo de teste de software; os erros de reconhecimento de fala e OCR não foram quantificados contra um gabarito manual. A diferença visual entre frames não mede a gravidade ou mesmo a existência de um defeito.
