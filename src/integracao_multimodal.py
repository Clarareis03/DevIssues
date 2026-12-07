"""DevIssues 3.0 — integração temporal de evidências de áudio e vídeo.

Execução: python -m src.integracao_multimodal --audio resultados/transcricao_audio.json --video resultados/evidencias_video.json
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any


def carregar_json(caminho: str | Path) -> dict[str, Any]:
    caminho = Path(caminho)
    if not caminho.is_file():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")
    with caminho.open(encoding="utf-8-sig") as arquivo:
        dados = json.load(arquivo)
    if not isinstance(dados, dict):
        raise ValueError(f"O arquivo {caminho} deve conter um objeto JSON.")
    return dados


def _numero(valor: Any, nome: str) -> float:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ValueError(f"{nome} deve ser um número em segundos.")
    valor = float(valor)
    if not math.isfinite(valor) or valor < 0:
        raise ValueError(f"{nome} deve ser finito e não negativo.")
    return valor


def _texto(valor: Any, nome: str, *, pode_vazio: bool = False) -> str:
    if not isinstance(valor, str) or (not pode_vazio and not valor.strip()):
        raise ValueError(f"{nome} deve ser um texto{' (pode ser vazio)' if pode_vazio else ' não vazio'}.")
    return valor.strip()


def validar_entradas(audio: dict[str, Any], video: dict[str, Any]) -> None:
    """Valida contrato, identidade e limites temporais dos dois módulos."""
    for nome, dados, lista in (("áudio", audio, "segmentos"), ("vídeo", video, "frames")):
        _texto(dados.get("video_id"), f"video_id do {nome}")
        duracao = _numero(dados.get("duracao_segundos"), f"duracao_segundos do {nome}")
        if not isinstance(dados.get(lista), list):
            raise ValueError(f"O campo {lista} do {nome} deve ser uma lista.")
        for indice, item in enumerate(dados[lista]):
            if not isinstance(item, dict):
                raise ValueError(f"{nome}[{indice}] deve ser um objeto.")
            if nome == "áudio":
                inicio = _numero(item.get("inicio"), f"segmentos[{indice}].inicio")
                fim = _numero(item.get("fim"), f"segmentos[{indice}].fim")
                _texto(item.get("texto"), f"segmentos[{indice}].texto", pode_vazio=True)
                if fim <= inicio or fim > duracao + 1e-6:
                    raise ValueError(f"Segmento {indice} com intervalo inválido.")
            else:
                tempo = _numero(item.get("tempo"), f"frames[{indice}].tempo")
                _texto(item.get("imagem"), f"frames[{indice}].imagem")
                _texto(item.get("texto_ocr"), f"frames[{indice}].texto_ocr", pode_vazio=True)
                if tempo > duracao + 1e-6:
                    raise ValueError(f"Frame {indice} fora da duração do vídeo.")
                imagem = Path(item["imagem"])
                if imagem.is_absolute() or ".." in imagem.parts:
                    raise ValueError("O caminho da imagem deve ser relativo à raiz e não pode conter '..'.")

    if audio["video_id"] != video["video_id"]:
        raise ValueError("video_id diferente entre os arquivos de áudio e vídeo.")
    if abs(float(audio["duracao_segundos"]) - float(video["duracao_segundos"])) > 0.1:
        raise ValueError("As durações do vídeo diferem em mais de 0,1 segundo.")


def _distancia_intervalo(tempo: float, inicio: float, fim: float) -> float:
    """Zero dentro do intervalo; distância em segundos fora dele."""
    return max(inicio - tempo, 0.0, tempo - fim)


def integrar(audio: dict[str, Any], video: dict[str, Any], tolerancia_segundos: float = 2.0) -> dict[str, Any]:
    """Associa a cada fala os frames mais próximos, preservando frames não associados.

    Frames dentro do intervalo da fala têm distância zero. Se não houver frames
    no intervalo, associa os próximos somente até a tolerância estabelecida.
    Um frame pode estar associado a mais de um segmento se eles se sobrepuserem.
    """
    validar_entradas(audio, video)
    tolerancia = _numero(tolerancia_segundos, "tolerancia_segundos")
    frames = sorted(video["frames"], key=lambda f: f["tempo"])
    segmentos = sorted(audio["segmentos"], key=lambda s: (s["inicio"], s["fim"]))
    registros: list[dict[str, Any]] = []
    usados: set[int] = set()

    for numero, segmento in enumerate(segmentos, start=1):
        inicio, fim = float(segmento["inicio"]), float(segmento["fim"])
        distancias = [_distancia_intervalo(float(f["tempo"]), inicio, fim) for f in frames]
        internos = [i for i, d in enumerate(distancias) if d == 0]
        if internos:
            indices = internos
        elif distancias and min(distancias) <= tolerancia:
            minimo = min(distancias)
            indices = [i for i, d in enumerate(distancias) if abs(d - minimo) < 1e-9]
        else:
            indices = []
        usados.update(indices)
        registros.append({
            "id_evidencia": f"{audio['video_id']}_fala_{numero:03d}",
            "video_id": audio["video_id"],
            "origem": "audio_e_video" if indices else "somente_audio",
            "inicio": inicio,
            "fim": fim,
            "transcricao": segmento["texto"],
            "frames": [
                {"tempo": float(frames[i]["tempo"]), "imagem": frames[i]["imagem"],
                 "texto_ocr": frames[i]["texto_ocr"], "distancia_segundos": round(distancias[i], 3)}
                for i in indices
            ],
            "classificacao": "evidencia_para_revisao",
        })

    for indice, frame in enumerate(frames):
        if indice not in usados:
            registros.append({
                "id_evidencia": f"{audio['video_id']}_frame_{indice + 1:03d}",
                "video_id": audio["video_id"],
                "origem": "somente_video",
                "inicio": float(frame["tempo"]),
                "fim": float(frame["tempo"]),
                "transcricao": "",
                "frames": [{"tempo": float(frame["tempo"]), "imagem": frame["imagem"],
                            "texto_ocr": frame["texto_ocr"], "distancia_segundos": 0.0}],
                "classificacao": "evidencia_para_revisao",
            })

    registros.sort(key=lambda r: (r["inicio"], r["fim"], r["id_evidencia"]))
    return {
        "video_id": audio["video_id"],
        "duracao_segundos": float(audio["duracao_segundos"]),
        "tolerancia_segundos": tolerancia,
        "total_segmentos_audio": len(segmentos),
        "total_frames_video": len(frames),
        "total_evidencias": len(registros),
        "evidencias": registros,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Integra evidências do DevIssues por timestamps.")
    parser.add_argument("--audio", default="resultados/transcricao_audio.json")
    parser.add_argument("--video", default="resultados/evidencias_video.json")
    parser.add_argument("--saida", default="resultados/evidencias_integradas.json")
    parser.add_argument("--tolerancia", type=float, default=2.0)
    args = parser.parse_args()
    integrado = integrar(carregar_json(args.audio), carregar_json(args.video), args.tolerancia)
    destino = Path(args.saida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(integrado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] {integrado['total_evidencias']} evidências salvas em {destino}")


if __name__ == "__main__":
    main()
