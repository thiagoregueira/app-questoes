from pathlib import Path
import re
import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
LETRAS = ["A", "B", "C", "D", "E"]


def _formatar_nome_assunto(nome_arquivo: str) -> str:
    """Transforma 'Questoes_Lei_de_Drogas.xlsx' em 'Lei de Drogas'."""
    nome = Path(nome_arquivo).stem
    nome = re.sub(r"^questoes[_\-\s]*", "", nome, flags=re.IGNORECASE)
    nome = nome.replace("_", " ").replace("-", " ").strip()
    return nome or Path(nome_arquivo).stem


def _parse_banca(raw_banca: str) -> dict:
    """Separa 'BANCA — ANO — CONCURSO (p. X)' em campos estruturados."""
    texto = str(raw_banca).strip()
    texto_limpo = re.sub(
        r"\s*\(p\.?\s*[\d\-–]+\)\s*$", "", texto, flags=re.IGNORECASE
    ).strip()
    partes = [p.strip() for p in re.split(r"\s*[—–]\s*", texto_limpo) if p.strip()]

    info = {"banca": texto_limpo, "ano": "", "concurso": ""}
    if len(partes) >= 2:
        info["banca"] = partes[0]
        if re.fullmatch(r"\d{4}", partes[1]):
            info["ano"] = partes[1]
            info["concurso"] = " — ".join(partes[2:])
        else:
            info["concurso"] = " — ".join(partes[1:])
    return info


def _parse_correta(valor) -> str:
    """Extrai a letra correta de valores como 'A', 'A — CERTO', 'B - ERRADO'."""
    match = re.match(r"^\s*([A-E])\b", str(valor).strip().upper())
    return match.group(1) if match else ""


def _limpar_enunciado(texto: str) -> str:
    """Remove numeração inicial fixa ('1. ', '2) ') para não conflitar com embaralhamento."""
    return re.sub(r"^\s*\d+[\.\)]\s*", "", str(texto).strip())


@st.cache_data(show_spinner=False)
def listar_assuntos() -> dict[str, Path]:
    """Retorna um dicionário {Nome do Assunto: Caminho do Excel}."""
    if not DATA_DIR.exists():
        return {}
    arquivos = sorted(DATA_DIR.glob("*.xlsx"))
    return {_formatar_nome_assunto(arq.name): arq for arq in arquivos}


@st.cache_data(show_spinner=False)
def carregar_questoes(caminho_arquivo: str) -> list[dict]:
    """Lê a planilha e retorna uma lista estruturada de questões."""
    df = pd.read_excel(caminho_arquivo)
    df.columns = [str(c).strip().upper() for c in df.columns]

    questoes = []
    for idx, row in df.iterrows():
        alternativas = {}
        for letra in LETRAS:
            col = f"ALTERNATIVA {letra}"
            if col in df.columns and pd.notna(row[col]):
                texto_alt = str(row[col]).strip()
                if texto_alt:
                    alternativas[letra] = texto_alt

        correta = _parse_correta(row.get("ALTERNATIVA CORRETA", ""))
        if not alternativas or correta not in alternativas:
            continue

        meta_banca = _parse_banca(row.get("BANCA", ""))
        questoes.append(
            {
                "id": idx + 1,
                "banca": meta_banca["banca"],
                "ano": meta_banca["ano"],
                "concurso": meta_banca["concurso"],
                "enunciado": _limpar_enunciado(row.get("QUESTAO", "")),
                "alternativas": alternativas,
                "correta": correta,
                "explicacao": str(row.get("EXPLICACAO", "")).strip(),
            }
        )
    return questoes
