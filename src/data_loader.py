from pathlib import Path
import re
import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
LETRAS = ["A", "B", "C", "D", "E"]

# Categorias fixas exibidas na tela inicial (mesmo quando ainda estiverem vazias)
CATEGORIAS_PADRAO = [
    "Leis Extravagantes",
    "Código Penal",
]

# Normaliza nomes de pasta sem acento ou com underline
MAPA_CATEGORIAS = {
    "leis extravagantes": "Leis Extravagantes",
    "leis_extravagantes": "Leis Extravagantes",
    "leis-extravagantes": "Leis Extravagantes",
    "codigo penal": "Código Penal",
    "codigo_penal": "Código Penal",
    "codigo-penal": "Código Penal",
    "código penal": "Código Penal",
    "código_penal": "Código Penal",
}


def _formatar_nome_assunto(nome_arquivo: str) -> str:
    """Transforma 'Questoes_Lei_de_Drogas.xlsx' em 'Lei de Drogas'."""
    nome = Path(nome_arquivo).stem
    nome = re.sub(r"^questoes[_\-\s]*", "", nome, flags=re.IGNORECASE)
    nome = nome.replace("_", " ").replace("-", " ").strip()
    return nome or Path(nome_arquivo).stem


def _formatar_nome_categoria(nome_pasta: str) -> str:
    """Normaliza o nome da subpasta para exibição no menu suspenso."""
    chave = nome_pasta.strip().lower()
    if chave in MAPA_CATEGORIAS:
        return MAPA_CATEGORIAS[chave]
    return nome_pasta.replace("_", " ").replace("-", " ").strip()


def _limpar_banca(valor) -> str:
    """Mantém o texto completo da banca em uma linha, removendo apenas '(p. X)' no final."""
    if pd.isna(valor):
        return ""
    texto = re.sub(r"\s+", " ", str(valor)).strip()
    texto = re.sub(
        r"\s*\(p{1,2}(?:ág)?\.?\s*[\d\s\-–,/]+\)\s*$",
        "",
        texto,
        flags=re.IGNORECASE,
    ).strip()
    return texto


def _parse_correta(valor, alternativas: dict[str, str]) -> str:
    """Extrai a letra correta ('A', 'B — ERRADO', 'Alternativa D') ou faz match pelo texto ('Certo', 'Errado')."""
    if pd.isna(valor):
        return ""
    texto = str(valor).strip()
    if not texto:
        return ""

    # 1) Tenta extrair letra explícita no início
    match = re.match(r"^(?:ALTERNATIVA\s+)?([A-E])\b", texto.upper())
    if match and match.group(1) in alternativas:
        return match.group(1)

    # 2) Fallback: compara com o texto das alternativas (ex.: "Certo", "Errado")
    texto_norm = re.sub(r"\s+", " ", texto).casefold()
    for letra, alt_texto in alternativas.items():
        if re.sub(r"\s+", " ", alt_texto).casefold() == texto_norm:
            return letra

    return ""


def _limpar_enunciado(texto: str) -> str:
    """Remove numeração inicial fixa ('1. ', '2) ') para não conflitar com embaralhamento."""
    return re.sub(r"^\s*\d+[\.\)]\s*", "", str(texto).strip())


@st.cache_data(show_spinner=False)
def listar_categorias() -> dict[str, dict[str, Path]]:
    """Retorna {Categoria: {Nome do Assunto: Caminho do Excel}}."""
    categorias: dict[str, dict[str, Path]] = {cat: {} for cat in CATEGORIAS_PADRAO}

    if not DATA_DIR.exists():
        return categorias

    # Lê subpastas dentro de data/
    for subpasta in sorted(DATA_DIR.iterdir()):
        if not subpasta.is_dir() or subpasta.name.startswith("."):
            continue
        nome_cat = _formatar_nome_categoria(subpasta.name)
        categorias.setdefault(nome_cat, {})
        for arq in sorted(subpasta.glob("*.xlsx")):
            if arq.name.startswith("~$"):
                continue
            categorias[nome_cat][_formatar_nome_assunto(arq.name)] = arq

    # Fallback: se houver algum .xlsx solto na raiz de data/, agrupa em "Outros Assuntos"
    arquivos_raiz = [
        arq for arq in sorted(DATA_DIR.glob("*.xlsx")) if not arq.name.startswith("~$")
    ]
    if arquivos_raiz:
        categorias["Outros Assuntos"] = {
            _formatar_nome_assunto(arq.name): arq for arq in arquivos_raiz
        }

    return categorias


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

        correta = _parse_correta(row.get("ALTERNATIVA CORRETA", ""), alternativas)
        if not alternativas or correta not in alternativas:
            continue

        questoes.append(
            {
                "id": idx + 1,
                "banca": _limpar_banca(row.get("BANCA", "")),
                "enunciado": _limpar_enunciado(row.get("QUESTAO", "")),
                "alternativas": alternativas,
                "correta": correta,
                "explicacao": str(row.get("EXPLICACAO", "")).strip(),
            }
        )
    return questoes
