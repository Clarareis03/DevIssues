# Roteiro da apresentação — DevIssues 3.0

**Tema:** Análise multimodal de evidências de problemas em software  
**Equipe:** Ayra Souza · Ana Beatriz Sena · Maria Clara Reis  
**Slides:** 12 · Etapa 3 (áudio e vídeo com módulos Python).

## Divisão sugerida

| Slides | Quem apresenta | Assuntos |
| :--- | :--- | :--- |
| **1–4** | **Ayra** | Contexto, problema, arquitetura e transcrição de áudio |
| **5–6** | **Ana Beatriz** | Extração de frames, OCR, mudanças visuais e exemplo real |
| **7–10** | **Maria Clara** | Integração temporal, resultados, dashboard e testes |
| **11–12** | **Equipe / Maria Clara** | Limitações, conclusão e repositório |

## Slide 1 — Abertura (Ayra)

“Nas etapas anteriores analisamos relatos textuais do GitHub. Agora ampliamos o DevIssues para gravações de testes de software, que possuem duas fontes de informação: fala e imagem. A proposta é relacionar essas fontes para registrar evidências verificáveis.”

## Slide 2 — Problema (Ayra)

“Nem sempre uma mensagem isolada explica uma falha. A fala pode descrever uma ação enquanto a tela mostra o resultado, então precisamos sincronizar esses registros. Nosso objetivo não é diagnosticar automaticamente o bug, mas organizar evidências para avaliação.”

## Slide 3 — Arquitetura (Ayra)

“Partimos de um MP4. O módulo de áudio usa FFmpeg e Whisper; o de vídeo usa OpenCV e Tesseract OCR. As duas saídas seguem um contrato JSON padronizado, e um módulo de integração combina tudo por timestamps para o dashboard.”

## Slide 4 — Áudio (Ayra)

“Meu componente extraiu e transcreveu a trilha sonora com timestamps. O vídeo de 33,567 segundos produziu nove segmentos. Um deles descreve a falha na sexta etapa do teste de login, que depois conseguimos relacionar à imagem.”

## Slide 5 — Vídeo (Ana Beatriz)

“Meu módulo extraiu 17 frames a cada dois segundos. Usei Tesseract para reconhecer textos na tela e calculei diferenças entre frames sucessivos para identificar mudanças visuais. O resultado ficou registrado em JSON com tempos e caminhos de imagem.”

## Slide 6 — OCR (Ana Beatriz)

“Por volta de 24 segundos, o OCR identificou termos associados a uma falha no passo 6 do teste. A tela mostra ‘Welcome back, Ada’ e a expectativa era ‘Welcome, Ada!’. Como o OCR pode errar caracteres, sempre mostramos o frame para conferência.”

## Slide 7 — Integração temporal (Maria Clara)

“Minha parte foi desenvolver a integração multimodal. O algoritmo confere o identificador e a duração dos JSONs, associa cada fala aos frames dentro do seu intervalo e, se necessário, usa uma tolerância de até dois segundos. Os frames não associados continuam disponíveis como evidências visuais.”

## Slide 8 — Resultados (Maria Clara)

“Nos dados reais, tivemos nove segmentos de áudio e 17 frames, mas geramos 13 registros de evidência porque um registro pode agrupar mais de um frame. Desses, nove contêm áudio e vídeo e quatro são somente visuais. Nenhuma fala ficou sem associação.”

## Slide 9 — Dashboard (Maria Clara)

“Também integrei os módulos na quinta página do Streamlit, mantendo as páginas anteriores. Aqui temos indicadores, uma linha do tempo, filtros por tipo de evidência, o texto transcrito, o OCR, os frames e a opção de exportar relatórios em JSON e CSV. Vou mostrar agora o uso com os arquivos reais.”

## Slide 10 — Testes e diário de bordo (Maria Clara)

“Criamos testes automatizados para as três partes e executamos a suíte completa no Windows. O resultado final foi 17 testes aprovados. Tivemos dois problemas de dependências: inicialmente faltava o OpenCV; depois o FFmpeg estava instalado, mas não disponível no PATH. Registramos a solução no diário e no README.”

## Slide 11 — Limitações (Equipe)

“Esta é uma demonstração com um vídeo. Os testes verificam o comportamento do programa, mas não medem automaticamente a acurácia do OCR ou do Whisper. Também não tratamos diferenças visuais como comprovação de bug: a validação humana continua necessária.”

## Slide 12 — Conclusão (Maria Clara / equipe)

“O DevIssues evoluiu da análise textual para uma aplicação que relaciona fala e imagem. O projeto reúne três etapas, uma interface e testes automatizados, com código e documentação disponíveis no GitHub. Obrigada!”

## Demonstração sugerida

1. Executar `python -m streamlit run app.py --server.port 8502`.
2. Abrir **Análise multimodal** e selecionar **Arquivos reais do projeto**.
3. Mostrar as métricas e a linha do tempo.
4. Abrir a evidência de **22,8 s** e observar o frame de 24 s.
5. Exibir OCR preservando as quebras de linha e baixar o CSV.

**Aviso metodológico:** falas e telas são dados de um vídeo de teste. O sistema associa registros, mas não valida automaticamente a causa ou severidade de defeitos.
