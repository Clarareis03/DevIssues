
import cv2
import pytesseract
import json

from pathlib import Path


# ==================================================
# 1. EXTRAÇÃO DE FRAMES
# ==================================================

def extrair_frames(caminho_video, pasta_saida, intervalo_segundos=2):

    video = cv2.VideoCapture(str(caminho_video))

    if not video.isOpened():
        raise ValueError("Não foi possível abrir o vídeo.")

    fps = video.get(cv2.CAP_PROP_FPS)
    total_frames = video.get(cv2.CAP_PROP_FRAME_COUNT)

    if fps <= 0:
        video.release()
        raise ValueError("Não foi possível identificar o FPS do vídeo.")

    duracao = total_frames / fps

    largura = int(video.get(cv2.CAP_PROP_FRAME_WIDTH))
    altura = int(video.get(cv2.CAP_PROP_FRAME_HEIGHT))

    pasta_saida = Path(pasta_saida)
    pasta_saida.mkdir(parents=True, exist_ok=True)

    frames = []
    numero_frame = 1

    for tempo in range(0, int(duracao) + 1, intervalo_segundos):

        video.set(cv2.CAP_PROP_POS_MSEC, tempo * 1000)

        sucesso, imagem = video.read()

        if sucesso:

            nome_arquivo = f"video_01_frame_{numero_frame:03d}.png"

            caminho_imagem = pasta_saida / nome_arquivo

            cv2.imwrite(str(caminho_imagem), imagem)

            frames.append({
                "tempo": float(tempo),
                "imagem": str(caminho_imagem)
            })

            numero_frame += 1

    video.release()

    print(f"Duração: {duracao:.2f} segundos")
    print(f"Resolução: {largura}x{altura}")
    print(f"Frames extraídos: {len(frames)}")

    return frames


# ==================================================
# 2. EXTRAÇÃO DE TEXTO COM OCR
# ==================================================

def extrair_texto_ocr(caminho_imagem):

    imagem = cv2.imread(str(caminho_imagem))

    if imagem is None:
        raise ValueError(f"Não foi possível abrir: {caminho_imagem}")

    texto = pytesseract.image_to_string(
        imagem,
        lang="eng",
        config="--psm 6"
    )

    return texto.strip()


# ==================================================
# 3. IDENTIFICAÇÃO DO STATUS DO TESTE
# ==================================================

def extrair_status(caminho_imagem):

    imagem = cv2.imread(str(caminho_imagem))

    if imagem is None:
        raise ValueError(f"Não foi possível abrir: {caminho_imagem}")

    # Recorta a região onde o status foi identificado
    recorte = imagem[300:470, 140:500]

    ampliado = cv2.resize(
        recorte,
        None,
        fx=4,
        fy=4,
        interpolation=cv2.INTER_CUBIC
    )

    texto = pytesseract.image_to_string(
        ampliado,
        lang="eng",
        config="--psm 7 -c tessedit_char_whitelist=FAILED"
    )

    texto = texto.strip().upper()

    if texto == "FAILED":
        return "FAILED"

    return ""


# ==================================================
# 4. PROCESSAMENTO DOS FRAMES
# ==================================================

def processar_frames(frames):

    evidencias = []

    for frame in frames:

        caminho = frame["imagem"]

        texto = extrair_texto_ocr(caminho)

        status = extrair_status(caminho)

        if status:
            texto = f"{status}\n{texto}".strip()

        evidencias.append({
            "tempo": frame["tempo"],
            "imagem": caminho,
            "texto_ocr": texto
        })

    return evidencias


# ==================================================
# 5. DETECÇÃO DE MUDANÇAS VISUAIS
# ==================================================

def detectar_mudancas(frames):

    pontuacoes = []

    for i in range(1, len(frames)):

        imagem_anterior = cv2.imread(
            frames[i - 1]["imagem"]
        )

        imagem_atual = cv2.imread(
            frames[i]["imagem"]
        )

        if imagem_anterior is None or imagem_atual is None:
            raise ValueError("Não foi possível carregar um dos frames.")

        # Converte as imagens para escala de cinza
        anterior = cv2.cvtColor(
            imagem_anterior,
            cv2.COLOR_BGR2GRAY
        )

        atual = cv2.cvtColor(
            imagem_atual,
            cv2.COLOR_BGR2GRAY
        )

        # Redimensiona para acelerar a comparação
        anterior = cv2.resize(anterior, (320, 180))
        atual = cv2.resize(atual, (320, 180))

        # Reduz pequenas variações e ruídos
        anterior = cv2.GaussianBlur(
            anterior,
            (5, 5),
            0
        )

        atual = cv2.GaussianBlur(
            atual,
            (5, 5),
            0
        )

        # Calcula a diferença entre os pixels
        diferenca = cv2.absdiff(anterior, atual)

        # Calcula a diferença média
        pontuacao = diferenca.mean()

        pontuacoes.append({
            "tempo_anterior": frames[i - 1]["tempo"],
            "tempo_atual": frames[i]["tempo"],
            "diferenca_media": round(float(pontuacao), 2)
        })

    return pontuacoes


# ==================================================
# 6. CLASSIFICAÇÃO DAS MUDANÇAS
# ==================================================

def classificar_mudancas(pontuacoes):

    for resultado in pontuacoes:

        valor = resultado["diferenca_media"]

        if valor < 10:
            classificacao = "baixa"

        elif valor < 30:
            classificacao = "moderada"

        else:
            classificacao = "alta"

        resultado["classificacao"] = classificacao

    return pontuacoes


# ==================================================
# 7. SALVAMENTO DAS MUDANÇAS VISUAIS
# ==================================================

def salvar_mudancas(pontuacoes, caminho_saida):

    resultado = {
        "video_id": "video_01",
        "mudancas": pontuacoes
    }

    caminho_saida = Path(caminho_saida)

    caminho_saida.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        caminho_saida,
        "w",
        encoding="utf-8"
    ) as arquivo:

        json.dump(
            resultado,
            arquivo,
            ensure_ascii=False,
            indent=4
        )

    print(f"\nMudanças visuais salvas em: {caminho_saida}")


# ==================================================
# 8. EXECUÇÃO PRINCIPAL
# ==================================================

if __name__ == "__main__":

    # Caminhos do projeto
    caminho_video = "dados/videos/video_01.mp4"

    pasta_frames = "resultados/frames"

    # Extrai os frames do vídeo
    frames = extrair_frames(
        caminho_video,
        pasta_frames,
        intervalo_segundos=2
    )

    # Executa o OCR
    evidencias = processar_frames(frames)

    # Monta o JSON conforme o contrato da integração
    resultado = {
        "video_id": "video_01",
        "duracao_segundos": 33.567,
        "frames": evidencias
    }

    # Cria a pasta de resultados
    pasta_resultados = Path("resultados")
    pasta_resultados.mkdir(exist_ok=True)

    # Salva as evidências do vídeo
    caminho_json = pasta_resultados / "evidencias_video.json"

    with open(
        caminho_json,
        "w",
        encoding="utf-8"
    ) as arquivo:

        json.dump(
            resultado,
            arquivo,
            ensure_ascii=False,
            indent=4
        )

    print("\nArquivo evidencias_video.json gerado com sucesso!")

    # Detecta mudanças visuais
    pontuacoes = detectar_mudancas(frames)

    # Classifica as mudanças
    pontuacoes = classificar_mudancas(pontuacoes)

    # Salva as mudanças visuais em um JSON separado
    salvar_mudancas(
        pontuacoes,
        "resultados/mudancas_visuais.json"
    )

    # Exibe os resultados
    print("\nCOMPARAÇÃO ENTRE FRAMES:")

    for resultado_mudanca in pontuacoes:

        print(
            f"{resultado_mudanca['tempo_anterior']}s -> "
            f"{resultado_mudanca['tempo_atual']}s | "
            f"Diferença: {resultado_mudanca['diferenca_media']} | "
            f"Classificação: {resultado_mudanca['classificacao']}"
        )

    print("\nProcessamento visual concluído!")
