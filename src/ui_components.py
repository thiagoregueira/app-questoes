import html
import json
import math
import re
import streamlit as st


def injetar_css() -> None:
    st.markdown(
        """
        <style>
        /* Remove a barra superior do Streamlit (Deploy, menu e linha decorativa) */
        header[data-testid="stHeader"],
        div[data-testid="stToolbar"],
        div[data-testid="stDecoration"],
        #MainMenu {
            display: none !important;
            height: 0 !important;
        }

        /* Layout responsivo centrado para desktop e mobile */
        .block-container {
            max-width: 720px;
            padding-top: 1.5rem !important;
            padding-bottom: 3rem;
        }

        /* Container do enunciado interativo sem espaço extra sobrando */
        div[data-testid="stIFrame"],
        div[data-testid="stElementContainer"]:has(iframe) {
            height: auto !important;
            overflow: visible !important;
            margin-bottom: 0 !important;
        }
        div[data-testid="stIFrame"] iframe {
            display: block;
            margin: 0 !important;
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

        /* Mantém tesoura + alternativa lado a lado no desktop e no celular */
        div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-cut_btn_"]) {
            flex-wrap: nowrap !important;
            align-items: center !important;
            gap: 0.55rem !important;
        }
        div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-cut_btn_"]) > div:first-child {
            flex: 0 0 44px !important;
            width: 44px !important;
            min-width: 44px !important;
        }
        div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-cut_btn_"]) > div:last-child {
            flex: 1 1 0% !important;
            min-width: 0 !important;
        }

        /* Botão de tesoura */
        div[class*="st-key-cut_btn_"] button {
            width: 42px !important;
            height: 42px !important;
            min-height: 42px !important;
            padding: 0 !important;
            border-radius: 10px !important;
            background-color: #16191D !important;
            border: 1px solid #2A2F36 !important;
            color: #9CA3AF !important;
            font-size: 1.05rem !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
        }
        div[class*="st-key-cut_btn_"] button:hover {
            border-color: #EF4444 !important;
            color: #F87171 !important;
            background-color: rgba(239, 68, 68, 0.12) !important;
        }
        div[class*="st-key-cut_btn_"][class*="_ativa"] button {
            border-color: #EF4444 !important;
            background-color: rgba(239, 68, 68, 0.22) !important;
            color: #FCA5A5 !important;
        }

        /* Botões das alternativas (antes de responder) — quebra de linha completa */
        div[class*="st-key-alt_btn_"] button {
            display: flex !important;
            align-items: center !important;
            justify-content: flex-start !important;
            gap: 0.9rem !important;
            text-align: left !important;
            padding: 0.85rem 1rem !important;
            min-height: 60px !important;
            height: auto !important;
            width: 100% !important;
            white-space: normal !important;
        }
        div[class*="st-key-alt_btn_"] button > div,
        div[class*="st-key-alt_btn_"] button div[data-testid="stMarkdownContainer"] {
            flex: 1 1 0% !important;
            min-width: 0 !important;
            max-width: 100% !important;
            display: block !important;
            text-align: left !important;
            margin: 0 !important;
            white-space: normal !important;
            overflow: visible !important;
        }
        div[class*="st-key-alt_btn_"] button p {
            width: 100% !important;
            text-align: left !important;
            margin: 0 !important;
            line-height: 1.45 !important;
            font-size: 0.98rem !important;
            color: #F3F4F6 !important;
            white-space: normal !important;
            overflow-wrap: break-word !important;
            word-break: normal !important;
            overflow: visible !important;
            text-overflow: unset !important;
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

        div[class*="st-key-alt_btn_A"] button::before { content: "A"; }
        div[class*="st-key-alt_btn_B"] button::before { content: "B"; }
        div[class*="st-key-alt_btn_C"] button::before { content: "C"; }
        div[class*="st-key-alt_btn_D"] button::before { content: "D"; }
        div[class*="st-key-alt_btn_E"] button::before { content: "E"; }

        /* Estilo da alternativa riscada */
        div[class*="st-key-alt_btn_"][class*="_riscada"] button {
            opacity: 0.45 !important;
            background-color: #111317 !important;
            border-style: dashed !important;
            border-color: #374151 !important;
        }
        div[class*="st-key-alt_btn_"][class*="_riscada"] button p {
            text-decoration: line-through !important;
            color: #9CA3AF !important;
        }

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

        /* Ajustes finos para telas de celular */
        @media (max-width: 640px) {
            .block-container {
                padding-left: 0.9rem !important;
                padding-right: 0.9rem !important;
            }
            div[class*="st-key-alt_btn_"] button {
                padding: 0.75rem 0.85rem !important;
                gap: 0.75rem !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _tokenizar_enunciado_html(enunciado: str) -> str:
    """Quebra o enunciado em spans de palavras e espaços para grifar/riscar."""
    linhas_html = []
    idx = 0
    for linha in enunciado.splitlines():
        partes = []
        for token in re.split(r"(\s+)", linha):
            if not token:
                continue
            if token.isspace():
                partes.append(f'<span class="sp">{token}</span>')
            else:
                partes.append(
                    f'<span class="w" data-i="{idx}">{html.escape(token)}</span>'
                )
                idx += 1
        linhas_html.append("".join(partes))
    return "<br>".join(linhas_html)


def _estimar_altura_iframe(enunciado: str, chars_por_linha: int, altura_linha: int) -> int:
    linhas = enunciado.splitlines() or [""]
    total_linhas = sum(max(1, math.ceil(len(ln) / chars_por_linha)) for ln in linhas)
    return 52 + total_linhas * altura_linha


def render_enunciado_interativo(enunciado: str, chave_marcacao: str) -> None:
    """Renderiza o enunciado com barra de caneta (Grifar / Riscar / Limpar)."""
    texto_html = _tokenizar_enunciado_html(enunciado)
    storage_key = json.dumps(f"pen_{chave_marcacao}")

    # Alturas responsivas proporcionais ao tamanho real da tela (fallback se o iframe for sandboxed)
    h_desktop = _estimar_altura_iframe(enunciado, chars_por_linha=68, altura_linha=28)
    h_tablet = _estimar_altura_iframe(enunciado, chars_por_linha=46, altura_linha=28)
    h_mobile = _estimar_altura_iframe(enunciado, chars_por_linha=34, altura_linha=27)

    st.markdown(
        f"""
        <style>
        div[data-testid="stIFrame"] iframe {{
            height: {h_desktop}px;
        }}
        @media (max-width: 640px) {{
            div[data-testid="stIFrame"] iframe {{
                height: {h_tablet}px;
            }}
        }}
        @media (max-width: 460px) {{
            div[data-testid="stIFrame"] iframe {{
                height: {h_mobile}px;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

    componente_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <style>
        * {{ box-sizing: border-box; }}
        html, body {{
            margin: 0;
            padding: 0;
            background-color: #0A0C0F;
            color: #F9FAFB;
            font-family: "Source Sans Pro", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            overflow-x: hidden;
        }}
        #root {{
            padding: 2px 0 6px 0;
        }}
        .pen-bar {{
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 8px;
            margin-bottom: 10px;
        }}
        .pen-btn {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: #16191D;
            color: #D1D5DB;
            border: 1px solid #2A2F36;
            border-radius: 8px;
            padding: 5px 11px;
            font-size: 0.84rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.15s ease;
            user-select: none;
        }}
        .pen-btn:hover {{
            border-color: #4B5563;
            color: #FFFFFF;
        }}
        .pen-btn.active-hl {{
            background: rgba(250, 204, 21, 0.22);
            border-color: #FACC15;
            color: #FEF08A;
        }}
        .pen-btn.active-st {{
            background: rgba(239, 68, 68, 0.22);
            border-color: #EF4444;
            color: #FCA5A5;
        }}
        .pen-hint {{
            font-size: 0.78rem;
            color: #6B7280;
            margin-left: auto;
        }}
        .q-text {{
            font-size: 1.08rem;
            line-height: 1.6;
            color: #F9FAFB;
            word-wrap: break-word;
            overflow-wrap: break-word;
        }}
        .q-text.marking {{
            user-select: none;
            -webkit-user-select: none;
            touch-action: none;
            cursor: crosshair;
        }}
        .w, .sp {{
            border-radius: 3px;
            padding: 1px 0;
            transition: background-color 0.1s ease, color 0.1s ease;
        }}
        .w.hl, .sp.hl {{
            background-color: #FDE047;
            color: #111827;
        }}
        .w.st, .sp.st {{
            text-decoration: line-through;
            text-decoration-color: #EF4444;
            text-decoration-thickness: 2px;
            color: #9CA3AF;
            opacity: 0.65;
        }}
        @media (max-width: 520px) {{
            .pen-hint {{
                display: none;
            }}
            .pen-btn {{
                padding: 5px 9px;
                font-size: 0.8rem;
            }}
            .q-text {{
                font-size: 1.02rem;
                line-height: 1.55;
            }}
        }}
    </style>
    </head>
    <body>
    <div id="root">
        <div class="pen-bar">
            <button type="button" id="btn-hl" class="pen-btn" title="Grifar palavras ou frases">🖍️ Grifar</button>
            <button type="button" id="btn-st" class="pen-btn" title="Riscar palavras ou frases"><s>S</s> Riscar</button>
            <button type="button" id="btn-clear" class="pen-btn" title="Limpar marcações">↺ Limpar</button>
            <span id="hint" class="pen-hint">Ative uma caneta e toque ou arraste no texto</span>
        </div>
        <div id="q-text" class="q-text">{texto_html}</div>
    </div>

    <script>
        const STORAGE_KEY = {storage_key};
        const qText = document.getElementById("q-text");
        const btnHl = document.getElementById("btn-hl");
        const btnSt = document.getElementById("btn-st");
        const btnClear = document.getElementById("btn-clear");
        const hint = document.getElementById("hint");

        let mode = null; // 'hl' | 'st' | null
        let marks = {{}};
        let isDragging = false;
        let dragAction = null; // 'hl' | 'st' | null

        try {{
            const saved = sessionStorage.getItem(STORAGE_KEY);
            if (saved) marks = JSON.parse(saved);
        }} catch (e) {{}}

        function saveMarks() {{
            try {{
                sessionStorage.setItem(STORAGE_KEY, JSON.stringify(marks));
            }} catch (e) {{}}
        }}

        function renderMarks() {{
            const words = qText.querySelectorAll(".w");
            words.forEach((el) => {{
                const i = el.dataset.i;
                el.classList.toggle("hl", marks[i] === "hl");
                el.classList.toggle("st", marks[i] === "st");
            }});

            const spaces = qText.querySelectorAll(".sp");
            spaces.forEach((sp) => {{
                const prev = sp.previousElementSibling;
                const next = sp.nextElementSibling;
                const prevM = prev && prev.dataset ? marks[prev.dataset.i] : null;
                const nextM = next && next.dataset ? marks[next.dataset.i] : null;
                sp.classList.toggle("hl", prevM === "hl" && nextM === "hl");
                sp.classList.toggle("st", prevM === "st" && nextM === "st");
            }});
        }}

        function updateButtons() {{
            btnHl.classList.toggle("active-hl", mode === "hl");
            btnSt.classList.toggle("active-st", mode === "st");
            qText.classList.toggle("marking", mode !== null);
            if (mode === "hl") {{
                hint.textContent = "Grifando: toque ou arraste nas palavras";
            }} else if (mode === "st") {{
                hint.textContent = "Riscando: toque ou arraste nas palavras";
            }} else {{
                hint.textContent = "Ative uma caneta e toque ou arraste no texto";
            }}
        }}

        btnHl.addEventListener("click", () => {{
            mode = mode === "hl" ? null : "hl";
            updateButtons();
        }});

        btnSt.addEventListener("click", () => {{
            mode = mode === "st" ? null : "st";
            updateButtons();
        }});

        btnClear.addEventListener("click", () => {{
            marks = {{}};
            saveMarks();
            renderMarks();
        }});

        function applyToWord(el) {{
            if (!el || !el.classList.contains("w")) return;
            const i = el.dataset.i;
            if (dragAction === null) {{
                delete marks[i];
            }} else {{
                marks[i] = dragAction;
            }}
            renderMarks();
        }}

        qText.addEventListener("pointerdown", (e) => {{
            if (!mode) return;
            const target = document.elementFromPoint(e.clientX, e.clientY);
            if (!target || !target.classList.contains("w")) return;
            e.preventDefault();
            isDragging = true;
            const i = target.dataset.i;
            dragAction = marks[i] === mode ? null : mode;
            applyToWord(target);
        }});

        window.addEventListener("pointermove", (e) => {{
            if (!isDragging || !mode) return;
            const target = document.elementFromPoint(e.clientX, e.clientY);
            applyToWord(target);
        }});

        function endDrag() {{
            if (!isDragging) return;
            isDragging = false;
            saveMarks();
        }}
        window.addEventListener("pointerup", endDrag);
        window.addEventListener("pointercancel", endDrag);

        function ajustarAltura() {{
            try {{
                if (window.frameElement) {{
                    const root = document.getElementById("root");
                    const h = Math.ceil(root.getBoundingClientRect().height) + 4;
                    window.frameElement.style.setProperty("height", h + "px", "important");
                    const parent = window.frameElement.parentElement;
                    if (parent) {{
                        parent.style.height = "auto";
                    }}
                }}
            }} catch (e) {{}}
        }}

        renderMarks();
        updateButtons();
        ajustarAltura();
        new ResizeObserver(ajustarAltura).observe(document.getElementById("root"));
        window.addEventListener("resize", ajustarAltura);
        if (document.fonts && document.fonts.ready) {{
            document.fonts.ready.then(ajustarAltura);
        }}
        setTimeout(ajustarAltura, 150);
    </script>
    </body>
    </html>
    """
    st.iframe(componente_html, height=h_desktop)


def render_cabecalho_questao(
    assunto: str,
    questao: dict,
    indice: int,
    total: int,
    acertos: int,
    erros: int,
    interativo: bool = False,
    chave_marcacao: str = "",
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

    if questao.get("banca"):
        st.markdown(
            f'<div class="meta-box">'
            f'<span class="meta-label">Banca:</span> '
            f'<span class="meta-value">{html.escape(questao["banca"])}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

    if interativo:
        render_enunciado_interativo(questao["enunciado"], chave_marcacao)
    else:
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
