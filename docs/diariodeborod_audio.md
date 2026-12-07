# Diário de bordo — DevIssues

**Integrante:** Ayra
**Componente:** Processamento de áudio (Etapa 3 — análise multimodal)
**Arquivos:** `src/audio.py`, `tests/test_audio.py`, `resultados/transcricao_audio.json`

---

## Entrada 1

**Componente:** Planejamento do módulo
**Problema:** Garantir que o JSON de áudio fosse aceito pela integração da Clara sem retrabalho.

**O que aconteceu:**

Antes de programar, li `docs/etapa3_integracao.md` e o validador em `src/integracao_multimodal.py`. O validador rejeita o arquivo se `fim <= inicio`, se `fim` passar de `duracao_segundos`, se o `video_id` for diferente do JSON de vídeo ou se as durações diferirem mais de 0,1 s.

**Solução encontrada:**

- `video_id` vem do nome do arquivo (`video_01.mp4` → `video_01`), igual ao que a Beatriz deve usar.
- A duração vem do `ffprobe` (com OpenCV como alternativa, usando frames/fps como na Aula 7), para bater com a do módulo de vídeo.
- Caminhos são resolvidos a partir da raiz do projeto, então o módulo funciona em qualquer computador.

**O que aprendemos:**

Ler o validador do colega antes de escrever o código evita descobrir o erro só na integração.

---

## Entrada 2

**Componente:** Extração do áudio
**Problema:** O Whisper precisa de um arquivo de áudio, mas a entrada é um MP4.

**Solução encontrada:**

Usei o `ffmpeg` para extrair a faixa de áudio em WAV mono, 16 kHz (formato que o Whisper usa internamente), em uma pasta temporária. Assim nenhum arquivo intermediário fica no repositório. Testado com o `video_01.mp4` real (33,567 s, áudio AAC 48 kHz estéreo).

**O que aprendemos:**

A Aula 6 mostra a frequência de amostragem de 48 kHz do arquivo original; para ASR, reduzir para 16 kHz mono não perde a fala e deixa o processamento mais leve.

---

## Entrada 3

**Componente:** Transcrição e timestamps
**Problema:** O exemplo da aula usa só `resultado["text"]` (texto corrido, sem tempos), mas precisamos de `inicio` e `fim` por trecho.

**Solução encontrada:**

O Whisper também devolve `resultado["segments"]`, com `start`, `end` e `text` por trecho. Usei esses valores, em segundos, arredondados para 2 casas. Também usei `condition_on_previous_text=False` para reduzir repetições em trechos longos e descartei trechos vazios, de duração zero e prováveis alucinações em silêncio (`no_speech_prob` alto e `avg_logprob` baixo).

**O que aprendemos:**

Dá para usar a mesma biblioteca da aula e obter os tempos; só era preciso olhar além do campo `text`.

---

## Entrada 4

**Componente:** Testes
**Problema:** JSON gerado era recusado pelo validador da Clara.

**O que aconteceu:**

Nos testes automatizados (`tests/test_audio.py`), um segmento que terminava depois do vídeo foi rejeitado. Eu limitava o `fim` à duração e só depois arredondava: 33,567 virava 33,57, maior que a duração.

**Solução encontrada:**

Inverti a ordem: arredonda primeiro e limita depois com `min(..., duracao)`. O teste passou a conferir isso e também passa o JSON pelo `validar_entradas` da Clara.

**O que aprendemos:**

Arredondar pode quebrar um limite; a checagem do limite deve vir por último.

---

## Entrada 5 — resultado real

**Problema:** A primeira transcrição saiu em português sem sentido ("Te huspe-se, vai chegar para ver orowlato") e as demais frases estavam em inglês.

**O que aconteceu:** O vídeo é narrado em inglês, mas o módulo usava `language="pt"` por padrão, como no exemplo da Aula 6. O Whisper tentou forçar o português sobre fala em inglês.

**Solução encontrada:** Rodei de novo com `--idioma en`. O último trecho passou a ser "Run the command on screen to see it fail." e o número de segmentos caiu de 12 para 9, porque frases curtas foram agrupadas.

**Problemas que restaram:** [ "sign and" / "logged in error": corrigi à mão? testei o modelo small? ]

**Modelo usado:** base | **Tempo de processamento:** [ ]

**O que aprendemos:** O idioma informado ao Whisper influencia muito a qualidade; no exemplo da aula era português, mas o idioma deve ser o do áudio real. Mesmo assim, a transcrição pode ter erros pequenos que mudam o sentido, então o resultado deve ser revisado por uma pessoa.

