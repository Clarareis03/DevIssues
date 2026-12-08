"""Página inicial do DevIssues — apresentação, navegação e visão geral."""
from __future__ import annotations

import html
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parent.parent
RESULTADOS = ROOT / "resultados"

ROXO = "#8B5CF6"
CIANO = "#39D6E7"
ROSA = "#F472B6"
VERDE = "#34D399"


def _ir_para(nome: str) -> None:
    """Callback: navegação atualizada antes de o widget ser renderizado."""
    st.session_state["nav_page"] = nome


def _resumo_video() -> dict | None:
    caminho = RESULTADOS / "resumo_evidencias.json"
    if not caminho.exists():
        return None
    try:
        import json
        conteudo = json.loads(caminho.read_text(encoding="utf-8-sig"))
        return conteudo if isinstance(conteudo, dict) else None
    except (OSError, ValueError):
        return None


def _card(titulo: str, numero: str, descricao: str, cor: str, pagina: str, rotulo: str, *, key: str) -> None:
    """Card explicativo acompanhado de um botão real de navegação."""
    st.markdown(
        f'<div class="portal-card" style="--card-accent:{cor}">'
        f'<div class="portal-card-number">{html.escape(numero)}</div>'
        f'<h3>{html.escape(titulo)}</h3>'
        f'<p>{html.escape(descricao)}</p>'
        f'</div>',
        unsafe_allow_html=True,
    )
    st.button(
        rotulo,
        key=key,
        on_click=_ir_para,
        args=(pagina,),
        use_container_width=True,
        type="primary" if pagina == "Análise multimodal" else "secondary",
    )


def mostrar_inicio(principal: pd.DataFrame | None = None, plot_estilo=None) -> None:
    """Exibe uma entrada guiada sem alterar a lógica das análises existentes."""
    st.markdown(
        """
<style>
.portal-topline{display:flex;flex-wrap:wrap;gap:9px;align-items:center;margin:3px 0 18px}
.portal-eyebrow{display:inline-flex;align-items:center;gap:7px;border:1px solid rgba(177,153,255,.25);
background:rgba(144,100,255,.10);border-radius:999px;color:#D2C4FF;padding:7px 12px;font-size:.7rem;
font-weight:800;letter-spacing:.09em}
.portal-topline .portal-light{color:#A9B4CF;font-size:.81rem}
.portal-hero{position:relative;overflow:hidden;border-radius:27px;
border:1px solid rgba(173,152,255,.25);padding:48px 44px 42px;
background:radial-gradient(circle at 88% 18%,rgba(158,92,255,.27),transparent 39%),
radial-gradient(circle at 80% 83%,rgba(50,183,214,.11),transparent 33%),
linear-gradient(120deg,#21183E 0%,#12162A 48%,#0D182B 100%);}
.portal-hero:after{content:"";position:absolute;right:-58px;top:-125px;width:440px;height:440px;
border:1px solid rgba(203,188,255,.16);border-radius:50%;pointer-events:none;box-shadow:0 0 0 52px rgba(183,148,255,.025),0 0 0 108px rgba(183,148,255,.021)}
.portal-hero .portal-kicker{color:#C4AEFF;letter-spacing:.17em;font-size:.72rem;font-weight:800;text-transform:uppercase}
.portal-hero h1{font-family:'Space Grotesk',sans-serif;font-weight:750;color:#FCFAFF;
font-size:clamp(2.4rem,5vw,4.1rem);letter-spacing:-.06em;line-height:1.06;margin:17px 0 15px;max-width:780px}
.portal-hero h1 span{background:linear-gradient(105deg,#DAC4FF,#BA91FF,#83DCE8);-webkit-background-clip:text;
background-clip:text;-webkit-text-fill-color:transparent}
.portal-hero p{font-size:1.035rem;color:#B8C1DA;line-height:1.7;max-width:660px;margin:0 0 27px}
.portal-teamline{color:#D6D7EA;font-size:.85rem;font-weight:550;padding-top:17px;
border-top:1px solid rgba(199,186,255,.16);max-width:660px}
.portal-teamline b{color:#C7ACFF}
.portal-section{display:flex;justify-content:space-between;align-items:end;flex-wrap:wrap;gap:8px;margin:34px 0 16px}
.portal-section h2{font-family:'Space Grotesk',sans-serif;font-size:1.55rem;font-weight:720;margin:0;color:#F6F5FF}
.portal-section p{margin:4px 0 0;color:#9EA9C7;font-size:.9rem}
.portal-card{border:1px solid rgba(178,159,248,.15);border-radius:19px;
background:linear-gradient(160deg,rgba(26,29,53,.94),rgba(17,21,38,.96));
padding:22px 22px 20px;min-height:206px;box-shadow:0 13px 28px rgba(4,6,15,.14);
position:relative;overflow:hidden;margin-bottom:10px}
.portal-card:before{content:"";position:absolute;top:0;left:0;right:0;height:3px;background:var(--card-accent)}
.portal-card-number{font-family:'Space Grotesk',sans-serif;font-weight:700;color:var(--card-accent);
font-size:.79rem;letter-spacing:.1em;margin-bottom:21px}
.portal-card h3{font-size:1.21rem!important;margin:0 0 8px!important;color:#F5F5FF!important}
.portal-card p{color:#AAB5CE;font-size:.89rem;line-height:1.6;margin:0}
.portal-stat{border:1px solid rgba(168,148,255,.14);border-radius:16px;padding:21px 20px;
background:linear-gradient(155deg,#191D33,#111626);height:100%}
.portal-stat strong{font-family:'Space Grotesk';font-size:2rem;color:#F7F3FF;display:block}
.portal-stat span{font-size:.83rem;color:#A8B4D0}
.portal-step{padding:20px 21px;border:1px solid rgba(171,155,255,.14);border-radius:16px;
background:rgba(23,27,48,.8);min-height:132px}
.portal-step b{color:#E8E3FF;font-family:'Space Grotesk';display:block;font-size:1.05rem;margin-bottom:9px}
.portal-step p{color:#9EABC6;font-size:.84rem;line-height:1.52;margin:0}
.portal-credit{text-align:center;padding:30px 15px 10px;color:#9FACCB;font-size:.9rem}
.portal-credit strong{color:#D0BEFF}
@media(max-width:800px){.portal-hero{padding:30px 24px}.portal-hero:after{display:none}
.portal-hero h1{font-size:2.6rem}.portal-card{min-height:195px}}
</style>
""",
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="portal-topline">'
        '<span class="portal-eyebrow">✦ DEVISSUES / INTELLIGENCE STUDIO</span>'
        '<span class="portal-light">Plataforma acadêmica de análise de dados não estruturados</span>'
        '</div>'
        '<div class="portal-hero">'
        '<div class="portal-kicker">TEXTO • INTELIGÊNCIA ARTIFICIAL • ÁUDIO • VÍDEO</div>'
        '<h1>Entenda o problema.<br><span>Encontre a evidência.</span></h1>'
        '<p>O DevIssues transforma relatos de software em informações que podem ser exploradas: '
        'identifica padrões em issues do GitHub, conecta textos semanticamente e reúne '
        'transcrições, frames e OCR para documentar evidências em gravações de testes.</p>'
        '<div class="portal-teamline">Desenvolvido por <b>Maria Clara Reis</b> · '
        '<b>Ana Beatriz Sena</b> · <b>Ayra Souza</b></div>'
        '</div>',
        unsafe_allow_html=True,
    )

    b1, b2, b3 = st.columns([1.1, 1.1, 1.3], gap="small")
    with b1:
        st.button("Explorar as análises →", type="primary", use_container_width=True,
                  on_click=_ir_para, args=("Visão geral",), key="home_explorar")
    with b2:
        st.button("Ver evidências multimodais ↗", use_container_width=True,
                  on_click=_ir_para, args=("Análise multimodal",), key="home_multimodal")
    with b3:
        st.link_button("Código no GitHub ↗", "https://github.com/Clarareis03/DevIssues",
                       use_container_width=True)

    resumo = _resumo_video()
    total_issues = len(principal) if principal is not None else 280
    numerovideo = resumo.get("quantidade_evidencias", "—") if resumo else "—"
    st.markdown(
        '<div class="portal-section"><div><h2>O projeto em números</h2>'
        '<p>Resultados do processamento textual e do experimento multimodal.</p></div></div>',
        unsafe_allow_html=True,
    )
    stats = [
        (str(total_issues), "Issues analisadas"),
        ("4", "Repositórios open source"),
        ("17", "Testes automatizados aprovados"),
        (str(numerovideo), "Evidências do vídeo real"),
    ]
    for coluna, (numero, label) in zip(st.columns(4, gap="medium"), stats):
        with coluna:
            st.markdown(
                '<div class="portal-stat"><strong>' + html.escape(numero) +
                '</strong><span>' + html.escape(label) + '</span></div>',
                unsafe_allow_html=True,
            )
    st.caption("Os 17 testes foram aprovados na validação local de 08/12/2026. "
               "As evidências do vídeo representam registros para revisão, não defeitos confirmados.")

    st.markdown(
        '<div class="portal-section"><div><h2>Escolha por onde começar</h2>'
        '<p>Cada análise tem um objetivo. Navegue pelos módulos de forma independente.</p>'
        '</div></div>', unsafe_allow_html=True,
    )

    cards = [
        ("01 / VISÃO GERAL", "Panorama das issues",
         "Explore bugs, funcionalidades, sentimentos e indicadores dos repositórios.",
         ROXO, "Visão geral", "Abrir visão geral →", "home_card_geral"),
        ("02 / NLP", "spaCy avançado",
         "Encontre erros, versões, bibliotecas e tecnologias em textos técnicos.",
         CIANO, "spaCy avançado", "Explorar entidades →", "home_card_spacy"),
        ("03 / SEMÂNTICA", "Embeddings",
         "Descubra semelhanças, clusters e pesquise issues pelo significado.",
         VERDE, "Embeddings", "Buscar issues →", "home_card_embed"),
    ]
    cols = st.columns(3, gap="medium")
    for col, args in zip(cols, cards):
        with col:
            _card(args[1], args[0], args[2], args[3], args[4], args[5], key=args[6])
    cols = st.columns([1, 1], gap="medium")
    with cols[0]:
        _card("Transformers", "04 / MODELOS DE LINGUAGEM",
              "Compare sentimento multilíngue, classificação zero-shot e resultados da etapa textual.",
              ROSA, "Transformers", "Explorar Transformers →", key="home_card_transformers")
    with cols[1]:
        _card("Análise multimodal", "05 / ÁUDIO + VÍDEO",
              "Veja gravações de testes com falas sincronizadas, OCR, frames e relatórios exportáveis.",
              "#C19CFF", "Análise multimodal", "Abrir laboratório multimodal →", key="home_card_multi")

    st.markdown(
        '<div class="portal-section"><div><h2>Como o DevIssues funciona</h2>'
        '<p>Três etapas conectadas em uma mesma experiência.</p></div></div>',
        unsafe_allow_html=True,
    )
    for col, (titulo, texto) in zip(st.columns(3, gap="medium"), [
        ("01 · Organizar", "Coleta de issues, padrões Regex, spaCy e categorias textuais."),
        ("02 · Entender", "Entidades, embeddings, agrupamento semântico e Transformers."),
        ("03 · Relacionar", "Transcrição com Whisper, frames com OpenCV, OCR e sincronização temporal."),
    ]):
        with col:
            st.markdown(
                f'<div class="portal-step"><b>{html.escape(titulo)}</b>'
                f'<p>{html.escape(texto)}</p></div>',
                unsafe_allow_html=True,
            )

    st.markdown(
        '<div class="portal-credit">Projeto acadêmico desenvolvido por '
        '<strong>Maria Clara Reis</strong>, <strong>Ana Beatriz Sena</strong> '
        'e <strong>Ayra Souza</strong> · Python · Streamlit · Inteligência Artificial</div>',
        unsafe_allow_html=True,
    )
