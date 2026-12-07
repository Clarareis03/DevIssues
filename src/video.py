
import cv2
from pathlib import Path


def extrair_frames(caminho_video, pasta_saida, intervalo_segundos=2):
    video = cv2.VideoCapture(str(caminho_video))

    if not video.isOpened():
        raise ValueError("Não foi possível abrir o vídeo.")

    fps = video.get(cv2.CAP_PROP_FPS)
    total_frames = video.get(cv2.CAP_PROP_FRAME_COUNT)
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

if __name__ == "__main__":
    frames = extrair_frames(
        "dados/videos/video_01.mp4",
        "resultados/frames",
        intervalo_segundos=2
    )

    for frame in frames:
        print(frame)