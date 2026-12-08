"""DevIssues 3.0 — processamento de áudio (Ayra).

Extrai o áudio de um vídeo, transcreve as falas com Whisper e salva um JSON
no contrato combinado com a equipe:

    {"video_id": "video_01", "duracao_segundos": 33.567,
     "segmentos": [{"inicio": 1.2, "fim": 4.8, "texto": "..."}]}

Execução (na raiz do repositório):
    python -m src.audio
    python -m src.audio --video dados/videos/video_01.mp4 --modelo base

Requisitos: `pip install openai-whisper` e o ffmpeg instalado no sistema.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[1]
VIDEO_PADRAO = "dados/videos/video_01.mp4"
SAIDA_PADRAO = "resultados/transcricao_audio.json"

# Limiares usados pelo próprio Whisper para considerar um trecho "sem fala".
LIMITE_SEM_FALA = 0.6
LIMITE_LOGPROB = -1.0


def _caminho(caminho: str | Path) -> Path:
    """Caminhos relativos são sempre resolvidos a partir da raiz do projeto."""
    caminho = Path(caminho)
    return caminho if caminho.is_absolute() else RAIZ / caminho


def _exigir_ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if not exe:
        raise RuntimeError("ffmpeg não encontrado. Instale-o e tente de novo "
                           "(Windows: `winget install ffmpeg`; Ubuntu: `apt install ffmpeg`).")
    return exe


def obter_duracao(video: str | Path) -> float:
    """Duração do vídeo em segundos (ffprobe; OpenCV como alternativa).

    É a mesma duração que o módulo de vídeo deve gravar (a integração aceita
    no máximo 0,1 s de diferença entre os dois JSONs).
    """
    video = _caminho(video)
    if shutil.which("ffprobe"):
        r = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", str(video)],
            capture_output=True, text=True)
        try:
            return round(float(r.stdout.strip()), 3)
        except ValueError:
            pass
    import cv2  # alternativa: frames / fps, como na Aula 7
    cap = cv2.VideoCapture(str(video))
    fps, total = cap.get(cv2.CAP_PROP_FPS), cap.get(cv2.CAP_PROP_FRAME_COUNT)
    cap.release()
    if fps <= 0:
        raise ValueError(f"Não foi possível obter a duração de {video}.")
    return round(total / fps, 3)


def extrair_audio(video: str | Path, destino: str | Path) -> Path:
    """Extrai o áudio do vídeo para WAV mono 16 kHz (formato ideal p/ Whisper)."""
    video, destino = _caminho(video), Path(destino)
    if not video.is_file():
        raise FileNotFoundError(f"Vídeo não encontrado: {video}")
    r = subprocess.run(
        [_exigir_ffmpeg(), "-y", "-v", "error", "-i", str(video),
         "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(destino)],
        capture_output=True, text=True)
    if r.returncode != 0 or not destino.is_file():
        raise RuntimeError(f"Falha ao extrair áudio: {r.stderr.strip() or 'vídeo sem faixa de áudio?'}")
    return destino


def transcrever(wav: str | Path, modelo: str = "base", idioma: str = "pt") -> list[dict[str, Any]]:
    """Transcreve com Whisper e devolve os segmentos brutos (start/end/text...)."""
    import whisper  # importado aqui para os testes não exigirem o modelo
    resultado = whisper.load_model(modelo).transcribe(
        str(wav), language=idioma, condition_on_previous_text=False)
    return resultado["segments"]


def montar_json(video_id: str, duracao: float, segmentos_brutos: list[dict[str, Any]]) -> dict[str, Any]:
    """Converte os segmentos do Whisper para o contrato, garantindo validade.

    - tempos em segundos, 2 casas decimais;
    - `fim` nunca passa da duração do vídeo (o Whisper às vezes estoura);
    - descarta trechos vazios, de duração zero e prováveis alucinações em silêncio.
    """
    segmentos = []
    for s in segmentos_brutos:
        texto = str(s.get("text", "")).strip()
        inicio = round(max(float(s["start"]), 0.0), 2)
        fim = min(round(float(s["end"]), 2), duracao)  # arredonda e só então limita
        if not texto or fim <= inicio:
            continue
        if s.get("no_speech_prob", 0) > LIMITE_SEM_FALA and s.get("avg_logprob", 0) < LIMITE_LOGPROB:
            continue
        segmentos.append({"inicio": inicio, "fim": fim, "texto": texto})
    return {"video_id": video_id, "duracao_segundos": duracao, "segmentos": segmentos}


def processar(video: str | Path = VIDEO_PADRAO, saida: str | Path = SAIDA_PADRAO,
              modelo: str = "base", idioma: str = "pt") -> dict[str, Any]:
    """Pipeline completo: duração → extrai áudio → transcreve → salva JSON UTF-8."""
    video_path = _caminho(video)
    if not video_path.is_file():
        raise FileNotFoundError(f"Vídeo não encontrado: {video_path}")
    duracao = obter_duracao(video_path)
    with tempfile.TemporaryDirectory() as tmp:
        wav = extrair_audio(video_path, Path(tmp) / "audio.wav")
        brutos = transcrever(wav, modelo, idioma)
    dados = montar_json(video_path.stem, duracao, brutos)
    saida_path = _caminho(saida)
    saida_path.parent.mkdir(parents=True, exist_ok=True)
    saida_path.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
    return dados


def main() -> None:
    p = argparse.ArgumentParser(description="Transcreve o áudio de um vídeo (DevIssues 3.0).")
    p.add_argument("--video", default=VIDEO_PADRAO)
    p.add_argument("--saida", default=SAIDA_PADRAO)
    p.add_argument("--modelo", default="base", help="tiny, base, small, medium...")
    p.add_argument("--idioma", default="pt")
    a = p.parse_args()
    dados = processar(a.video, a.saida, a.modelo, a.idioma)
    print(f"video_id: {dados['video_id']} | duração: {dados['duracao_segundos']} s "
          f"| segmentos: {len(dados['segmentos'])}")
    for s in dados["segmentos"]:
        print(f"[{s['inicio']:6.2f} → {s['fim']:6.2f}] {s['texto']}")
    print(f"Salvo em {a.saida}")


if __name__ == "__main__":
    main()