# Diário de bordo — DevIssues

**Integrante:** Ana Beatriz  
**Componente:** Processamento visual de vídeo (Etapa 3 — análise multimodal)  
**Arquivos:** `src/video.py`, `tests/test_video.py`, `resultados/evidencias_video.json`, `resultados/mudancas_visuais.json`, `resultados/frames/`

---

## Entrada 1

**Componente:** Planejamento do módulo  
**Problema:** Desenvolver o processamento visual garantindo que os resultados fossem compatíveis com a integração multimodal da Clara.

**O que aconteceu:**

Antes de implementar o módulo, defini as informações que precisariam ser extraídas do vídeo e a estrutura esperada para o arquivo JSON. Também considerei o contrato de integração da equipe, que exige o mesmo `video_id` e uma duração compatível com a informação gerada pelo módulo de áudio.

**Solução encontrada:**

- Utilizei o identificador `video_01`, correspondente ao arquivo `video_01.mp4`.
- Padronizei a duração em `33.567` segundos, conforme a medição com `ffprobe`.
- Defini os caminhos das imagens relativos à raiz do projeto.
- Organizei as evidências com os campos `tempo`, `imagem` e `texto_ocr`.

**O que aprendemos:**

Definir previamente o formato dos dados e considerar o contrato de integração facilita a comunicação entre os módulos e evita incompatibilidades na etapa de integração.

---

## Entrada 2

**Componente:** Extração de frames  
**Problema:** Analisar um vídeo inteiro diretamente é mais complexo, pois precisamos identificar momentos representativos e registrar quando eles acontecem.

**O que aconteceu:**

Utilizei a biblioteca OpenCV (`cv2`) para abrir o vídeo, obter informações como duração, FPS, quantidade de frames e resolução, além de realizar a extração das imagens.

**Solução encontrada:**

Implementei a função `extrair_frames()`, que captura um frame a cada 2 segundos e salva as imagens no diretório `resultados/frames/`.

O processamento do vídeo real apresentou os seguintes resultados:

- Duração: 33,567 segundos.
- Resolução: 1920 × 1080 pixels.
- Intervalo de extração: 2 segundos.
- Total de imagens geradas: 17 frames.

As imagens foram nomeadas sequencialmente, de `video_01_frame_001.png` até `video_01_frame_017.png`.

**O que aprendemos:**

A extração em intervalos regulares permite reduzir a quantidade de imagens analisadas, mantendo uma representação dos principais momentos do vídeo. Também aprendemos a utilizar os metadados do vídeo para controlar o processamento.

---

## Entrada 3

**Componente:** Reconhecimento óptico de caracteres (OCR)  
**Problema:** Além das imagens, era necessário identificar textos exibidos na tela, como mensagens, informações de erro e comandos apresentados durante a execução do sistema.

**O que aconteceu:**

Para realizar o reconhecimento de texto, utilizei o Tesseract OCR, integrado ao Python pela biblioteca `pytesseract`. Também utilizei a biblioteca Pillow para trabalhar com as imagens.

Configurei o reconhecimento para o idioma inglês (`eng`), considerando que o conteúdo exibido no vídeo estava nesse idioma.

**Solução encontrada:**

Implementei a função `extrair_texto_ocr()`, responsável por ler as imagens e retornar os textos identificados.

Também desenvolvi a função `extrair_status()` para reconhecer a indicação de falha (`FAILED`) em uma região específica da imagem.

O processamento permitiu identificar informações como:

- Mensagens de falha nos testes automatizados.
- Campos de preenchimento do formulário de login.
- Mensagem apresentada pelo sistema: `Welcome back, Ada`.
- Resultado esperado: `Welcome, Ada!`.
- Erro no carregamento do avatar da usuária.

**O que aprendemos:**

O OCR permite transformar informações visuais em dados textuais que podem ser utilizados em análises posteriores. Entretanto, a qualidade do reconhecimento depende da resolução, da posição dos elementos e da legibilidade do texto. Por isso, o resultado precisa ser revisado.

---

## Entrada 4

**Componente:** Detecção e classificação de mudanças visuais  
**Problema:** A extração de frames e o OCR identificam o conteúdo visual, mas também era necessário detectar quando ocorriam mudanças relevantes entre os momentos do vídeo.

**O que aconteceu:**

Implementei uma comparação entre frames consecutivos utilizando OpenCV. Para isso, as imagens foram convertidas para escala de cinza, redimensionadas e suavizadas com GaussianBlur. Em seguida, utilizei `cv2.absdiff()` para calcular a diferença entre as imagens.

A partir dessa comparação, foi calculada a diferença média dos pixels, gerando uma pontuação para cada intervalo.

**Solução encontrada:**

Desenvolvi as funções `detectar_mudancas()` e `classificar_mudancas()`.

Para classificar os resultados, utilizei os seguintes limites heurísticos:

- Diferença inferior a 10: mudança baixa.
- Diferença entre 10 e 30: mudança moderada.
- Diferença igual ou superior a 30: mudança alta.

Os resultados foram salvos separadamente em `resultados/mudancas_visuais.json`, contendo os tempos anterior e atual, a diferença média e a classificação.

No vídeo analisado, foram identificados 16 intervalos de comparação, classificados em:

- 9 mudanças baixas.
- 4 mudanças moderadas.
- 3 mudanças altas.

**O que aprendemos:**

A comparação de imagens permite identificar alterações visuais ao longo do vídeo. Também foi possível compreender que a diferença de pixels não representa necessariamente a importância semântica de uma mudança. Os limites utilizados são heurísticos e foram definidos para este experimento, não devendo ser considerados universais.

---

## Entrada 5

**Componente:** Testes e validação  
**Problema:** Garantir que as funções desenvolvidas apresentassem resultados consistentes e que os arquivos gerados pudessem ser utilizados pela equipe.

**O que aconteceu:**

Criei o arquivo `tests/test_video.py`, utilizando o módulo `unittest` do Python para testar as funcionalidades implementadas.

Foram desenvolvidos cinco testes para verificar:

- Classificação das mudanças visuais.
- Detecção de diferenças entre imagens.
- Processamento dos frames.
- Salvamento do arquivo JSON.
- Comportamento nos limites de classificação.

Também executei a suíte completa de testes do projeto para verificar a compatibilidade com os módulos de áudio e integração multimodal.

**Solução encontrada:**

Executei os testes a partir da raiz do projeto com:

`python -m unittest discover -s tests -v`

Inicialmente, dois testes do módulo de áudio falharam porque o FFmpeg não estava instalado no ambiente. Após a instalação pelo Homebrew, os testes foram executados novamente.

**Resultado:**

- Testes de áudio: 4 aprovados.
- Testes de integração multimodal: 8 aprovados.
- Testes de vídeo: 5 aprovados.
- Total: 17 testes aprovados.

**O que aprendemos:**

Os testes automatizados ajudam a identificar problemas antes da integração final. Também foi possível compreender a importância de verificar as dependências externas utilizadas pelo projeto, como o FFmpeg.

---

## Entrada 6 — Resultado real e integração

**Componente:** Geração das evidências visuais  
**Problema:** Consolidar os resultados do processamento em um arquivo estruturado, garantindo que as informações pudessem ser utilizadas pelos demais integrantes.

**O que aconteceu:**

Após executar o processamento no vídeo real, gerei o arquivo `resultados/evidencias_video.json`, reunindo os timestamps, os caminhos das imagens e os textos identificados pelo OCR.

Também verifiquei a existência das imagens e a consistência das principais informações do JSON.

**Solução encontrada:**

O arquivo final apresentou:

- `video_id`: `video_01`.
- `duracao_segundos`: `33.567`.
- Total de frames: 17.
- Primeiro frame: 0 segundo.
- Último frame: 32 segundos.

A duração foi comparada com a informada pelo módulo de áudio, apresentando diferença de 0,000 segundo. Portanto, atende ao limite de tolerância de 0,1 segundo definido para a integração.

Os 17 arquivos de imagem também foram confirmados no diretório de resultados.

**Problemas que restaram:**

O OCR apresentou algumas inconsistências pontuais na identificação de caracteres e palavras. Como o reconhecimento automático pode gerar erros, os textos extraídos devem ser interpretados considerando o conteúdo visual original.

A detecção de mudanças também utiliza diferenças de pixels, portanto não identifica, por si só, se uma alteração é semanticamente importante para o usuário.

**O que aprendemos:**

A geração de evidências estruturadas permite que informações visuais sejam utilizadas em conjunto com os dados de áudio. Também aprendemos que a validação dos arquivos, dos caminhos e dos timestamps é tão importante quanto a implementação das funções de processamento.

---

## Resultado final

O módulo de processamento visual foi desenvolvido e executado com sucesso no vídeo selecionado para o projeto DevIssues.

Foram implementadas a extração de frames, a identificação de textos por OCR e a detecção e classificação de mudanças visuais. Os resultados foram organizados em arquivos JSON e as funcionalidades passaram pelos cinco testes específicos do módulo de vídeo.

A execução conjunta da suíte de testes também apresentou 17 testes aprovados, incluindo os módulos de áudio e integração multimodal.

**Principais arquivos entregues:**

- `src/video.py`
- `tests/test_video.py`
- `resultados/evidencias_video.json`
- `resultados/mudancas_visuais.json`
- `resultados/frames/`

**Conclusão:** A etapa permitiu aplicar técnicas de visão computacional e reconhecimento de texto para transformar informações visuais de um vídeo em evidências estruturadas, contribuindo para a análise multimodal do projeto DevIssues.