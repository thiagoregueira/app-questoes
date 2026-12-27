import html
import re
import streamlit as st


def injetar_css() -> None:
    st.markdown(
        """
        <style>
        /* Layout responsivo centrado para desktop e mobile */
        .block-container {
            max-width: 720px;
            padding-top: 1.2rem;
            padding-bottom: 3rem;
        }

        /* Cabeçalho de progresso e metadados */
        .top-progress {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding-bottom: 0.6rem;
            margin-bottom: 0.9rem;
            border-bottom: 1px solid #262A30;
            font-size: 0.95rem;
            color: #C9D1D9;
        }
        .score-pills {
            display: flex;
            gap: 0.5rem;
            font-size: 0.85rem;
            font-weight: 600;
        }
        .pill-ok {
            background: rgba(70, 107, 135, 0.25);
            color: #8FC1E3;
            padding: 2px 10px;
            border-radius: 999px;
        }
        .pill-err {
            background: rgba(224, 30, 30, 0.2);
            color: #FF7B7B;
            padding: 2px 10px;
            border-radius: 999px;
        }

        .subject-tag {
            font-size: 0.88rem;
            color: #9CA3AF;
            margin-bottom: 0.7rem;
        }
        .meta-box {
            margin-bottom: 1.1rem;
            line-height: 1.55;
            font-size: 0.96rem;
        }
        .meta-label {
            font-weight: 700;
            color: #FFFFFF;
        }
        .meta-value {
            color: #D1D5DB;
        }
        .question-text {
            font-size: 1.08rem;
            line-height: 1.6;
            color: #F9FAFB;
            margin-bottom: 1.25rem;
            white-space: pre-line;
        }

        /* Botões secundários gerais (Voltar, Ver explicação, Home) */
        div[data-testid="stButton"] button[kind="secondary"] {
            background-color: #16191D;
            color: #F3F4F6;
            border: 1px solid #2A2F36;
            border-radius: 12px;
            padding: 0.75rem 1rem;
            min-height: 48px;
            line-height: 1.45;
            font-size: 0.98rem;
            transition: border-color 0.15s ease, background-color 0.15s ease;
        }
        div[data-testid="stButton"] button[kind="secondary"]:hover {
            border-color: #466B87;
            background-color: #1D2228;
            color: #FFFFFF;
        }

        /* Botões das alternativas (antes de responder) — idênticos aos cards respondidos */
        div[class*="st-key-alt_btn_"] button {
            display: flex !important;
            align-items: center !important;
            justify-content: flex-start !important;
            gap: 0.9rem !important;
            text-align: left !important;
            padding: 0.85rem 1rem !important;
            min-height: 60px !important;
            width: 100% !important;
        }
        div[class*="st-key-alt_btn_"] button div[data-testid="stMarkdownContainer"],
        div[class*="st-key-alt_btn_"] button p {
            text-align: left !important;
            margin: 0 !important;
            line-height: 1.45 !important;
            font-size: 0.98rem !important;
            color: #F3F4F6 !important;
        }
        div[class*="st-key-alt_btn_"] button::before {
            flex-shrink: 0;
            width: 34px;
            height: 34px;
            border-radius: 50%;
            border: 2px solid #9CA3AF;
            color: #F3F4F6;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            font-size: 0.95rem;
            transition: border-color 0.15s ease, color 0.15s ease;
        }
        div[class*="st-key-alt_btn_"] button:hover::before {
            border-color: #8FC1E3;
            color: #FFFFFF;
        }

        .st-key-alt_btn_A button::before { content: "A"; }
        .st-key-alt_btn_B button::before { content: "B"; }
        .st-key-alt_btn_C button::before { content: "C"; }
        .st-key-alt_btn_D button::before { content: "D"; }
        .st-key-alt_btn_E button::before { content: "E"; }

        /* Botão primário ("Próxima questão" / Iniciar) */
        div[data-testid="stButton"] button[kind="primary"] {
            background-color: #466B87;
            color: #FFFFFF;
            border: none;
            border-radius: 10px;
            padding: 0.7rem 1.4rem;
            font-weight: 600;
            font-size: 1rem;
        }
        div[data-testid="stButton"] button[kind="primary"]:hover {
            background-color: #547E9E;
        }
        div[data-testid="stButton"] button[kind="primary"]:disabled {
            background-color: #4B5056;
            color: #9CA3AF;
            opacity: 0.65;
        }

        /* Cards de alternativa após responder */
        .alt-card {
            display: flex;
            align-items: center;
            gap: 0.9rem;
            padding: 0.85rem 1rem;
            margin-bottom: 0.6rem;
            border-radius: 12px;
            font-size: 0.98rem;
            line-height: 1.45;
            border: 1px solid transparent;
        }
        .alt-neutral {
            background-color: #16191D;
            border-color: #262A30;
            color: #9CA3AF;
        }
        .alt-correct {
            background-color: #466B87;
            border-color: #5F89A8;
            color: #FFFFFF;
            font-weight: 500;
        }
        .alt-wrong {
            background-color: #D91E18;
            border-color: #F03E3E;
            color: #FFFFFF;
            font-weight: 500;
        }
        .alt-badge {
            flex-shrink: 0;
            width: 34px;
            height: 34px;
            border-radius: 50%;
            border: 2px solid currentColor;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            font-size: 0.95rem;
        }

        /* Card de Explicação (estilo claro legível sobre fundo escuro) */
        .explanation-card {
            background-color: #E5E7EB;
            color: #111827;
            border-radius: 14px;
            padding: 1.25rem 1.35rem;
            margin-top: 0.75rem;
            line-height: 1.6;
            font-size: 0.97rem;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.35);
        }
        .explanation-title {
            font-weight: 700;
            font-size: 1.05rem;
            margin-bottom: 0.65rem;
            color: #0F172A;
        }
        .explanation-card p {
            margin: 0 0 0.6rem 0;
        }
        .explanation-card p:last-child {
            margin-bottom: 0;
        }
        .explanation-gabarito {
            margin-top: 0.85rem;
            padding-top: 0.65rem;
            border-top: 1px solid #CBD5E1;
            font-weight: 700;
            color: #1E3A5F;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_cabecalho_questao(
    assunto: str, questao: dict, indice: int, total: int, acertos: int, erros: int
) -> None:
    st.markdown(
        f"""
        <div class="top-progress">
            <span><strong>{indice + 1}</strong> de {total}</span>
            <div class="score-pills">
                <span class="pill-ok">✓ {acertos}</span>
                <span class="pill-err">✕ {erros}</span>
            </div>
        </div>
        <div class="subject-tag">Matéria: <strong>{html.escape(assunto)}</strong></div>
        """,
        unsafe_allow_html=True,
    )

    linhas_meta = [
        f'<div><span class="meta-label">Banca:</span> '
        f'<span class="meta-value">{html.escape(questao["banca"])}</span></div>'
    ]
    if questao["ano"]:
        linhas_meta.append(
            f'<div><span class="meta-label">Ano:</span> '
            f'<span class="meta-value">{html.escape(questao["ano"])}</span></div>'
        )
    if questao["concurso"]:
        linhas_meta.append(
            f'<div><span class="meta-label">Concurso:</span> '
            f'<span class="meta-value">{html.escape(questao["concurso"])}</span></div>'
        )

    st.markdown(
        f'<div class="meta-box">{"".join(linhas_meta)}</div>', unsafe_allow_html=True
    )
    st.markdown(
        f'<div class="question-text">{html.escape(questao["enunciado"])}</div>',
        unsafe_allow_html=True,
    )


def render_alternativas_respondidas(
    alternativas: dict, escolhida: str, correta: str
) -> None:
    blocos = []
    for letra, texto in alternativas.items():
        if letra == correta:
            classe = "alt-correct"
            icone = "✓"
        elif letra == escolhida:
            classe = "alt-wrong"
            icone = "✕"
        else:
            classe = "alt-neutral"
            icone = letra

        blocos.append(
            f"""
            <div class="alt-card {classe}">
                <div class="alt-badge">{icone}</div>
                <div>{html.escape(texto)}</div>
            </div>
            """
        )
    st.markdown("".join(blocos), unsafe_allow_html=True)


def render_explicacao(explicacao: str, correta: str) -> None:
    """Formata a explicação em parágrafos limpos e destaca itens (A:, B:, Base no material:)."""
    linhas = [ln.strip() for ln in explicacao.splitlines() if ln.strip()]
    paragrafos_html = []

    for ln in linhas:
        seguro = html.escape(ln)
        seguro = re.sub(
            r"^(Correta:\s*[A-E][^.]*\.|[A-E]:\s*(?:Incorreta|Errado|Correta)\.?|Base no material:)",
            r"<strong>\1</strong>",
            seguro,
        )
        paragrafos_html.append(f"<p>{seguro}</p>")

    conteudo = (
        "".join(paragrafos_html)
        if paragrafos_html
        else "<p>Sem comentário cadastrado.</p>"
    )

    st.markdown(
        f"""
        <div class="explanation-card">
            <div class="explanation-title">Comentário:</div>
            {conteudo}
            <div class="explanation-gabarito">Gabarito: Letra "{html.escape(correta)}"</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
