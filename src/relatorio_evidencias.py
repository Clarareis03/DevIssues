"""DevIssues 3.0 — exportação de evidências multimodais para CSV e JSON."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

from src.integracao_multimodal import carregar_json


COLUNAS = [
    "id_evidencia", "video_id", "origem", "inicio", "fim", "transcricao",
    "qtd_frames", "tem_ocr", "textos_ocr", "imagens", "classificacao",
]


def resumir_linha(evidencia: dict[str, Any]) -> dict[str, Any]:
    frames = evidencia.get("frames", [])
    return {
        "id_evidencia": evidencia["id_evidencia"],
        "video_id": evidencia["video_id"],
        "origem": evidencia["origem"],
        "inicio": evidencia["inicio"],
        "fim": evidencia["fim"],
        "transcricao": evidencia.get("transcricao", ""),
        "qtd_frames": len(frames),
        "tem_ocr": "SIM" if any(f.get("texto_ocr", "").strip() for f in frames) else "NÃO",
        "textos_ocr": " | ".join(f.get("texto_ocr", "") for f in frames if f.get("texto_ocr", "").strip()),
        "imagens": " | ".join(f["imagem"] for f in frames),
        "classificacao": evidencia["classificacao"],
    }


def exportar_relatorio(dados: dict[str, Any], destino_csv: str | Path, destino_json: str | Path) -> None:
    registros = dados.get("evidencias")
    if not isinstance(registros, list):
        raise ValueError("O JSON integrado deve conter uma lista de evidencias.")
    caminho_csv, caminho_json = Path(destino_csv), Path(destino_json)
    caminho_csv.parent.mkdir(parents=True, exist_ok=True)
    caminho_json.parent.mkdir(parents=True, exist_ok=True)

    with caminho_csv.open("w", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=COLUNAS)
        escritor.writeheader()
        escritor.writerows(resumir_linha(registro) for registro in registros)

    resumo = {
        "video_id": dados["video_id"],
        "duracao_segundos": dados["duracao_segundos"],
        "quantidade_evidencias": len(registros),
        "quantidade_com_audio_e_video": sum(r["origem"] == "audio_e_video" for r in registros),
        "quantidade_somente_audio": sum(r["origem"] == "somente_audio" for r in registros),
        "quantidade_somente_video": sum(r["origem"] == "somente_video" for r in registros),
        "nota_metodologica": "Os registros representam indícios para revisão humana, não bugs confirmados.",
    }
    caminho_json.write_text(json.dumps(resumo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera CSV de evidências e resumo JSON.")
    parser.add_argument("--entrada", default="resultados/evidencias_integradas.json")
    parser.add_argument("--csv", default="resultados/relatorio_evidencias.csv")
    parser.add_argument("--resumo", default="resultados/resumo_evidencias.json")
    args = parser.parse_args()
    dados = carregar_json(args.entrada)
    exportar_relatorio(dados, args.csv, args.resumo)
    print(f"[OK] CSV: {args.csv}\n[OK] Resumo: {args.resumo}")


if __name__ == "__main__":
    main()
