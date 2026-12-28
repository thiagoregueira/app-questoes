import random
import streamlit as st

from src.data_loader import carregar_questoes, listar_categorias
from src.ui_components import (
    injetar_css,
    render_alternativas_respondidas,
    render_cabecalho_questao,
    render_explicacao,
)

st.set_page_config(
    page_title="Resolução de Questões",
    page_icon="🎯",
    layout="centered",
    initial_sidebar_state="collapsed",
)

injetar_css()


def inicializar_estado() -> None:
    defaults = {
        "tela": "home",
        "sessao_id": 0,
        "assunto_atual": None,
        "questoes": [],
        "indice": 0,
        "respostas": {},  # {indice: letra_escolhida}
        "riscadas": {},  # {indice: set(letras_riscadas)}
        "mostrar_explicacao": False,
        "embaralhar": False,
    }
    for chave, valor in defaults.items():
        if chave not in st.session_state:
            st.session_state[chave] = valor


def iniciar_sessao(assunto: str, lista_questoes: list[dict], embaralhar: bool) -> None:
    questoes = list(lista_questoes)
    if embaralhar:
        random.shuffle(questoes)

    st.session_state.sessao_id += 1
    st.session_state.tela = "quiz"
    st.session_state.assunto_atual = assunto
    st.session_state.questoes = questoes
    st.session_state.indice = 0
    st.session_state.respostas = {}
    st.session_state.riscadas = {}
    st.session_state.mostrar_explicacao = False


def voltar_home() -> None:
    st.session_state.tela = "home"
    st.session_state.mostrar_explicacao = False


def responder_questao(letra: str) -> None:
    idx = st.session_state.indice
    if idx not in st.session_state.respostas:
        st.session_state.respostas[idx] = letra


def alternar_riscada(letra: str) -> None:
    idx = st.session_state.indice
    riscadas = st.session_state.riscadas.setdefault(idx, set())
    if letra in riscadas:
        riscadas.remove(letra)
    else:
        riscadas.add(letra)


def proxima_questao() -> None:
    st.session_state.mostrar_explicacao = False
    if st.session_state.indice + 1 < len(st.session_state.questoes):
        st.session_state.indice += 1
    else:
        st.session_state.tela = "resumo"


def alternar_explicacao() -> None:
    st.session_state.mostrar_explicacao = not st.session_state.mostrar_explicacao


def tela_home() -> None:
    st.title("🎯 Caderno de Questões")
    st.caption("Escolha uma matéria abaixo para abrir os assuntos.")

    categorias = listar_categorias()
    embaralhar = st.toggle(
        "Embaralhar ordem das questões",
        value=st.session_state.embaralhar,
    )
    st.session_state.embaralhar = embaralhar
    st.divider()

    todas_questoes = []
    total_assuntos = 0

    for nome_categoria, assuntos in categorias.items():
        questoes_por_assunto = {
            nome_assunto: carregar_questoes(str(caminho))
            for nome_assunto, caminho in assuntos.items()
        }
        questoes_categoria = [
            q for lista in questoes_por_assunto.values() for q in lista
        ]
        todas_questoes.extend(questoes_categoria)
        total_assuntos += len(questoes_por_assunto)

        qtd_assuntos = len(questoes_por_assunto)
        qtd_questoes = len(questoes_categoria)

        if qtd_assuntos > 0:
            rotulo_assunto = "assunto" if qtd_assuntos == 1 else "assuntos"
            titulo_menu = (
                f"📂  {nome_categoria}  —  {qtd_assuntos} {rotulo_assunto} "
                f"({qtd_questoes} questões)"
            )
        else:
            titulo_menu = f"📂  {nome_categoria}  —  Em breve"

        with st.expander(titulo_menu, expanded=False):
            if not questoes_por_assunto:
                st.caption(
                    f"Nenhum assunto cadastrado em {nome_categoria} ainda. "
                    "Adicione planilhas `.xlsx` na subpasta correspondente dentro de `data/`."
                )
            else:
                for nome_assunto, questoes in questoes_por_assunto.items():
                    if st.button(
                        f"📘  {nome_assunto}  ({len(questoes)} questões)",
                        key=f"assunto_{nome_categoria}_{nome_assunto}",
                        use_container_width=True,
                    ):
                        iniciar_sessao(nome_assunto, questoes, embaralhar)
                        st.rerun()

                if qtd_assuntos > 1 and questoes_categoria:
                    if st.button(
                        f"🔀  Simulado — {nome_categoria} ({qtd_questoes} questões)",
                        key=f"simulado_{nome_categoria}",
                        use_container_width=True,
                    ):
                        iniciar_sessao(
                            f"{nome_categoria} (Simulado)",
                            questoes_categoria,
                            embaralhar=True,
                        )
                        st.rerun()

    if total_assuntos > 1 and todas_questoes:
        st.write("")
        if st.button(
            f"🔀  Simulado Geral — Todos os Assuntos ({len(todas_questoes)} questões)",
            type="primary",
            use_container_width=True,
        ):
            iniciar_sessao("Todos os Assuntos", todas_questoes, embaralhar=True)
            st.rerun()


def tela_quiz() -> None:
    questoes = st.session_state.questoes
    idx = st.session_state.indice
    questao = questoes[idx]
    respostas = st.session_state.respostas
    riscadas_atual = st.session_state.riscadas.get(idx, set())
    ja_respondeu = idx in respostas

    acertos = sum(
        1 for i, resp in respostas.items() if resp == questoes[i]["correta"]
    )
    erros = len(respostas) - acertos

    if st.button("← Voltar aos assuntos", key="btn_voltar"):
        voltar_home()
        st.rerun()

    render_cabecalho_questao(
        assunto=st.session_state.assunto_atual,
        questao=questao,
        indice=idx,
        total=len(questoes),
        acertos=acertos,
        erros=erros,
        interativo=not ja_respondeu,
        chave_marcacao=f"s{st.session_state.sessao_id}_q{idx}",
    )

    # Alternativas
    if not ja_respondeu:
        for letra, texto in questao["alternativas"].items():
            esta_riscada = letra in riscadas_atual
            col_tesoura, col_alt = st.columns([1, 11], vertical_alignment="center")
            with col_tesoura:
                st.button(
                    "✂",
                    key=f"cut_btn_{letra}_ativa" if esta_riscada else f"cut_btn_{letra}",
                    help="Desriscar alternativa" if esta_riscada else "Riscar alternativa",
                    on_click=alternar_riscada,
                    args=(letra,),
                )
            with col_alt:
                st.button(
                    texto,
                    key=f"alt_btn_{letra}_riscada" if esta_riscada else f"alt_btn_{letra}",
                    use_container_width=True,
                    on_click=responder_questao,
                    args=(letra,),
                )
    else:
        render_alternativas_respondidas(
            alternativas=questao["alternativas"],
            escolhida=respostas[idx],
            correta=questao["correta"],
        )

    st.write("")

    # Botão "Próxima questão" (habilitado somente após responder)
    eh_ultima = idx + 1 == len(questoes)
    label_proxima = "Finalizar e ver resultado" if eh_ultima else "Próxima questão"
    col_esq, col_centro, col_dir = st.columns([1, 2, 1])
    with col_centro:
        st.button(
            label_proxima,
            type="primary",
            disabled=not ja_respondeu,
            use_container_width=True,
            on_click=proxima_questao,
        )

    # Botão "Explicação" abaixo do botão "Próxima questão"
    if ja_respondeu:
        st.write("")
        label_exp = (
            "🎓 Ocultar explicação"
            if st.session_state.mostrar_explicacao
            else "🎓 Ver explicação"
        )
        _, col_exp, _ = st.columns([1, 2, 1])
        with col_exp:
            st.button(
                label_exp,
                use_container_width=True,
                on_click=alternar_explicacao,
            )

        if st.session_state.mostrar_explicacao:
            render_explicacao(questao["explicacao"], questao["correta"])


def tela_resumo() -> None:
    questoes = st.session_state.questoes
    respostas = st.session_state.respostas
    total = len(questoes)
    acertos = sum(
        1 for i, resp in respostas.items() if resp == questoes[i]["correta"]
    )
    erros = total - acertos
    aproveitamento = (acertos / total * 100) if total else 0.0

    st.title("📊 Resultado do Treino")
    st.subheader(st.session_state.assunto_atual)

    c1, c2, c3 = st.columns(3)
    c1.metric("Acertos", acertos)
    c2.metric("Erros", erros)
    c3.metric("Aproveitamento", f"{aproveitamento:.1f}%")

    st.progress(aproveitamento / 100)
    st.write("")

    erradas = [
        questoes[i] for i, resp in respostas.items() if resp != questoes[i]["correta"]
    ]

    if erradas:
        if st.button(
            f"🔁 Refazer apenas as que errei ({len(erradas)})",
            type="primary",
            use_container_width=True,
        ):
            iniciar_sessao(
                f"{st.session_state.assunto_atual} (Revisão de Erros)",
                erradas,
                embaralhar=False,
            )
            st.rerun()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Refazer assunto", use_container_width=True):
            iniciar_sessao(
                st.session_state.assunto_atual,
                questoes,
                embaralhar=st.session_state.embaralhar,
            )
            st.rerun()
    with col2:
        if st.button("📚 Escolher outro assunto", use_container_width=True):
            voltar_home()
            st.rerun()


inicializar_estado()

if st.session_state.tela == "home":
    tela_home()
elif st.session_state.tela == "quiz":
    tela_quiz()
elif st.session_state.tela == "resumo":
    tela_resumo()
