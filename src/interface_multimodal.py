"""Interface Streamlit da terceira etapa: evidências multimodais.

Separada do app principal para preservar as páginas de NLP já existentes.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.integracao_multimodal import integrar, carregar_json
from src.relatorio_evidencias import resumir_linha


ROOT = Path(__file__).resolve().parent.parent
EXEMPLOS = ROOT / "exemplos" / "etapa3"
RESULTADOS = ROOT / "resultados"


def _json_bytes(dados: dict) -> bytes:
    return (json.dumps(dados, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def _carregar_upload(arquivo) -> dict:
    dado = json.load(arquivo)
    if not isinstance(dado, dict):
        raise ValueError("O JSON precisa conter um objeto na raiz.")
    return dado


def _imagem_segura(caminho: str) -> Path | None:
    """Permite exibir apenas imagens que existam dentro da raiz do repositório."""
    destino = (ROOT / caminho).resolve()
    if destino != ROOT and ROOT not in destino.parents:
        return None
    if destino.is_file() and destino.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
        return destino
    return None


def _mostrar_frame(frame: dict, indice: int) -> None:
    esquerda, direita = st.columns([1, 2], gap="medium")
    with esquerda:
        caminho = _imagem_segura(str(frame.get("imagem", "")))
        if caminho:
            st.image(str(caminho), caption=f"Frame {indice} · {float(frame['tempo']):.1f}s", use_container_width=True)
        else:
            st.info("Imagem não disponível no repositório.")
    with direita:
        st.caption(f"FRAME {indice:02d} · {float(frame['tempo']):.2f} s")
        ocr = frame.get("texto_ocr", "") or ""
        if ocr.strip():
            st.caption("TEXTO RECONHECIDO • OCR")
            st.code(ocr, language=None, wrap_lines=True)
            if re.search(r"\\b(FAILED|ERROR|EXCEPTION|TRACEBACK|TIMEOUT)\\b", ocr, flags=re.IGNORECASE):
                st.caption("⚠️ Termo de falha no OCR — indício para revisão, não confirmação de defeito.")
        else:
            st.caption("Nenhum texto reconhecido pelo OCR.")
        st.caption(f"Arquivo: {frame.get('imagem', '—')}")


def mostrar_pagina_multimodal(mini=None, titulo_secao=None, plot_estilo=None) -> None:
    """Renderiza página isolada para ser chamada pelo app.py."""
    st.markdown("### Evidências que conectam fala e imagem.")
    st.caption("DevIssues 3.0 · Sincronização temporal de segmentos de áudio e frames extraídos do vídeo.")
    st.info("Esta seção reúne indícios para revisão humana; os registros não representam bugs automaticamente confirmados.")

    modo = st.radio(
        "Fonte das evidências",
        ["Exemplo simulado", "Arquivos reais do projeto", "Enviar dois JSONs"],
        horizontal=True,
        help="O exemplo simulado é apenas para testar a integração antes da entrega dos módulos de áudio e vídeo.",
    )
    audio = video = None
    if modo == "Exemplo simulado":
        st.warning("MODO DEMONSTRAÇÃO — Todos os eventos abaixo são fictícios. Nenhum vídeo real foi processado.")
        caminhos = (EXEMPLOS / "transcricao_audio.json", EXEMPLOS / "evidencias_video.json")
        if all(c.exists() for c in caminhos):
            audio, video = (carregar_json(c) for c in caminhos)
        else:
            st.error("JSONs de demonstração não encontrados em exemplos/etapa3/.")
            return
    elif modo == "Arquivos reais do projeto":
        caminhos = (RESULTADOS / "transcricao_audio.json", RESULTADOS / "evidencias_video.json")
        if not all(c.exists() for c in caminhos):
            st.warning("Os dois JSONs reais ainda não estão disponíveis em resultados/. Aguardando módulos de áudio e vídeo.")
            return
        audio, video = (carregar_json(c) for c in caminhos)
    else:
        col_a, col_v = st.columns(2, gap="large")
        with col_a:
            a = st.file_uploader("Transcrição de áudio (JSON)", type=["json"], key="multimodal_audio")
        with col_v:
            v = st.file_uploader("Evidências de vídeo (JSON)", type=["json"], key="multimodal_video")
        if a is None or v is None:
            st.caption("Envie os dois arquivos para gerar a integração. Eles não são salvos automaticamente no repositório.")
            return
        try:
            audio, video = _carregar_upload(a), _carregar_upload(v)
        except (ValueError, json.JSONDecodeError, UnicodeDecodeError) as erro:
            st.error(f"Não foi possível abrir os JSONs: {erro}")
            return

    tolerancia = st.slider("Tolerância para associar frame a uma fala (segundos)", 0.0, 5.0, 2.0, 0.5)
    try:
        dados = integrar(audio, video, tolerancia_segundos=tolerancia)
    except (ValueError, TypeError, KeyError) as erro:
        st.error(f"Entradas incompatíveis com o contrato da equipe: {erro}")
        return

    evidencias = dados["evidencias"]
    ambas = sum(e["origem"] == "audio_e_video" for e in evidencias)
    somente_audio = sum(e["origem"] == "somente_audio" for e in evidencias)
    somente_video = sum(e["origem"] == "somente_video" for e in evidencias)
    met = [
        (len(evidencias), "Evidências"),
        (ambas, "Áudio + vídeo"),
        (somente_audio, "Somente áudio"),
        (somente_video, "Somente vídeo"),
    ]
    cols = st.columns(4)
    for col, (numero, rotulo) in zip(cols, met):
        if mini is not None:
            col.markdown(mini(numero, rotulo), unsafe_allow_html=True)
        else:
            col.metric(rotulo, numero)

    if modo == "Arquivos reais do projeto":
        mudancas_path = RESULTADOS / "mudancas_visuais.json"
        if mudancas_path.is_file():
            try:
                mudancas = carregar_json(mudancas_path)
                if mudancas.get("video_id") == dados["video_id"] and isinstance(mudancas.get("mudancas"), list):
                    por_classe = pd.Series(
                        [m.get("classificacao", "não informada") for m in mudancas["mudancas"]]
                    ).value_counts()
                    st.caption(
                        "Mudanças visuais entre frames · " +
                        "  |  ".join(f"{classe}: {n}" for classe, n in por_classe.items())
                    )
            except (OSError, ValueError, json.JSONDecodeError):
                st.caption("Resumo das mudanças visuais indisponível.")

    st.write("")
    if titulo_secao:
        titulo_secao("Linha do tempo", "Ocorrências em segundos; os marcadores não indicam defeitos confirmados.")
    else:
        st.subheader("Linha do tempo")

    if evidencias:
        tabela = pd.DataFrame([resumir_linha(e) for e in evidencias])
        rotulos = {
            "audio_e_video": "Áudio + vídeo",
            "somente_audio": "Somente áudio",
            "somente_video": "Somente vídeo",
        }
        grafico = tabela[["id_evidencia", "inicio", "origem", "transcricao"]].copy()
        grafico["Tipo"] = grafico["origem"].map(rotulos)
        fig = px.scatter(
            grafico, x="inicio", y="Tipo", color="Tipo",
            hover_data=["id_evidencia", "transcricao"],
            color_discrete_map={"Áudio + vídeo": "#8B5CF6", "Somente áudio": "#39D6E7", "Somente vídeo": "#F472B6"},
        )
        fig.update_traces(marker=dict(size=15, line=dict(width=2, color="#0D1020")))
        fig.update_layout(xaxis_title="Tempo do vídeo (segundos)", yaxis_title="", showlegend=False)
        if plot_estilo:
            fig = plot_estilo(fig, 320)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        if titulo_secao:
            titulo_secao("Explorar evidências", "Consulte falas, textos detectados por OCR e imagens disponíveis.")
        else:
            st.subheader("Explorar evidências")
        filtro = st.selectbox("Tipo de evidência", ["Todas", *rotulos.values()])
        filtradas = evidencias if filtro == "Todas" else [e for e in evidencias if rotulos[e["origem"]] == filtro]
        for e in filtradas:
            texto = e.get("transcricao", "").strip()
            rotulo = rotulos[e["origem"]]
            with st.expander(f"{e['inicio']:.1f}s · {rotulo} · {texto[:68] or 'Evidência visual'}"):
                st.markdown(f"**Identificador:** `{e['id_evidencia']}`")
                st.markdown(f"**Transcrição:** {texto or 'Sem fala associada'}")
                for i, frame in enumerate(e["frames"], start=1):
                    _mostrar_frame(frame, i)
                st.caption("Classificação: evidência para revisão humana.")
        st.dataframe(tabela, use_container_width=True, hide_index=True)
        csv = tabela.to_csv(index=False).encode("utf-8-sig")
    else:
        st.info("Nenhuma evidência disponível nos arquivos selecionados.")
        csv = pd.DataFrame(columns=[
            "id_evidencia", "video_id", "origem", "inicio", "fim", "transcricao",
            "qtd_frames", "tem_ocr", "textos_ocr", "imagens", "classificacao"
        ]).to_csv(index=False).encode("utf-8-sig")

    st.write("")
    st.markdown("#### Exportar resultados")
    c1, c2 = st.columns(2)
    with c1:
        st.download_button("Baixar evidências integradas (JSON)", _json_bytes(dados),
                           file_name=f"{dados['video_id']}_evidencias_integradas.json",
                           mime="application/json", use_container_width=True)
    with c2:
        st.download_button("Baixar relatório (CSV)", csv,
                           file_name=f"{dados['video_id']}_relatorio_evidencias.csv",
                           mime="text/csv", use_container_width=True)
    st.caption("A exportação reflete os arquivos selecionados nesta sessão; não substitui os resultados da equipe no GitHub.")
