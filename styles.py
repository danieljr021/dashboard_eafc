# styles.py
import streamlit as st

FUTURE_CSS = '''
<style>
/* =================== Variáveis de tema =================== */
:root{
  --bg: #000000;
  --panel: #0a0a0a;
  --surface: #111119;
  --surface-2: #13131f;
  --text: #E5E7EB;
  --muted: #9CA3AF;
  --border: #2a2a2a;
  --border-light: #3b3f46;     /* cinza mais claro para bordas */
  --chip: #2f3540;
  --chip-light: #3b4252;
  --blue: #3B82F6;
  --danger: #B91C1C;

  /* ===== Drawer (ajuste se necessário) ===== */
  --header-h: 56px;            /* altura do cabeçalho */
  --sidebar-w: 19rem;          /* largura estimada da sidebar */
  --drawer-w: 360px;           /* largura do painel de filtros */
}

/* ===== Fundo / textos ===== */
html, body, [data-testid="stAppViewContainer"], .stApp {
  background: var(--bg) !important;
  color: var(--text) !important;
}

/* ===== Cabeçalho nativo ===== */
[data-testid="stHeader"]{
  display: flex !important;
  background: var(--bg) !important;
  color: var(--text) !important;
  height: var(--header-h) !important;
  border-bottom: 1px solid rgba(255,255,255,0.10);
  box-shadow: none !important;
  position: sticky; top: 0; z-index: 1000;
}

/* ===== Sidebar ===== */
[data-testid="stSidebar"]{
  display: block !important;
  visibility: visible !important;
  opacity: 1 !important;
  background: var(--panel) !important;
  border-right: 1px solid rgba(255,255,255,0.08);
}

/* ===== Conteúdo: abaixo do header ===== */
[data-testid="stAppViewContainer"] > .main{
  margin-top: calc(var(--header-h) + 8px) !important;
  padding-top: .4rem !important;
}

/* ===== DataFrames ===== */
.stDataFrame, .stTable {
  border-radius: 12px; overflow: hidden;
  border: 1px solid rgba(255,255,255,0.06);
}

/* ===== Menu lateral: botões ===== */
[data-testid="stSidebar"] .stButton > button {
  width: 100%;
  text-align: left;
  background: var(--surface);
  color: var(--text);
  border: 1px solid rgba(255,255,255,0.12);
  border-radius: 12px;
  padding: 10px 12px;
  margin: 6px 0;
  transition: all .2s ease;
}
[data-testid="stSidebar"] .stButton > button:hover {
  border-color: rgba(59,130,246,0.6);
  background: var(--surface-2);
}
[data-testid="stSidebar"] .stButton > button:disabled {
  border-color: var(--blue) !important;
  box-shadow: 0 0 0 2px var(--blue) inset !important;
  background: #0B1F33 !important;
  color: #fff !important;
  opacity: 1 !important;
  cursor: default !important;
}

/* ===== Botão fechar sidebar ===== */
button[title*="Close"], button[aria-label*="Close"],
[data-testid="baseButton-header"], button[kind="header"] {
  background: #2a2a2a !important;
  color: #fff !important;
  border: 1px solid rgba(255,255,255,0.1) !important;
}

/* =================== CONTROLES (100% em cinza) =================== */
[data-testid="stTextInput"] input{
  background-color: var(--surface) !important;
  color: var(--text) !important;
  border: 1px solid var(--border-light) !important;
  box-shadow: none !important;
}
[data-testid="stDateInput"] input{
  background-color: var(--surface) !important;
  color: var(--text) !important;
  border: 1px solid var(--border-light) !important;
  box-shadow: none !important;
}
[data-testid="stDateInput"] [role="dialog"],
[data-testid="stDateInput"] [data-baseweb="calendar"]{
  background: var(--panel) !important;
  color: var(--text) !important;
  border: 1px solid var(--border-light) !important;
}
[data-baseweb="select"]{
  background: var(--surface) !important;
  color: var(--text) !important;
}
[data-baseweb="select"] div[role="combobox"]{
  background: var(--surface) !important;
  color: var(--text) !important;
  border: 1px solid var(--border-light) !important;
  box-shadow: none !important;
}
[data-baseweb="select"] [role="listbox"]{
  background: var(--panel) !important;
  color: var(--text) !important;
  border: 1px solid var(--border) !important;
}
[data-baseweb="select"] li[aria-selected="true"]{
  background-color: var(--chip-light) !important;
  color: var(--text) !important;
}
[data-baseweb="select"] li:hover{
  background-color: var(--chip) !important;
}
[data-baseweb="tag"]{
  background-color: var(--chip) !important;
  color: var(--text) !important;
  border-color: var(--border-light) !important;
}
input[type="checkbox"], input[type="radio"], input[type="range"] {
  accent-color: var(--muted) !important;
}

/* =================== File Uploader =================== */
[data-testid="stFileUploaderDropzone"],
[data-testid="stFileUploader"] section{
  background: var(--surface) !important;
  color: var(--text) !important;
  border: 1px dashed var(--border-light) !important;
}
[data-testid="stFileUploader"] p, [data-testid="stFileUploader"] label{
  color: var(--text) !important;
}

/* ===== Botões "primary" (Limpar sessão) em vermelho ===== */
.stButton > button[kind="primary"]{
  background: var(--danger) !important;
  border-color: #DC2626 !important;
  color: #fff !important;
}
.stButton > button[kind="primary"]:hover{
  background: #991B1B !important;
  border-color: #EF4444 !important;
}

/* =================== Expander (estilo base) =================== */
[data-testid="stExpander"] details{
  background: var(--panel) !important;
  border: 1px solid var(--border-light) !important;
  border-radius: 12px !important;
}
[data-testid="stExpander"] summary{
  background: var(--surface) !important;
  color: var(--text) !important;
  border-bottom: 1px solid var(--border-light) !important;
  padding: .6rem .9rem !important;
  cursor: pointer;
}
[data-testid="stExpander"] details[open] > summary{
  background: var(--surface-2) !important;
}
[data-testid="stExpander"] .streamlit-expanderContent{
  background: var(--panel) !important;
  padding: .6rem .9rem !important;
}

/* =================== Drawer lateral (expander da SIDEBAR) =================== */
/* Quando o expander da sidebar abre, vira um painel FIXO à direita da sidebar */
[data-testid="stSidebar"] [data-testid="stExpander"] details[open]{
  position: fixed !important;
  top: var(--header-h) !important;
  left: calc(var(--sidebar-w) + 8px) !important;
  width: var(--drawer-w) !important;
  max-width: calc(100vw - var(--sidebar-w) - 24px) !important;
  height: calc(100vh - var(--header-h) - 16px) !important;
  overflow: auto !important;
  z-index: 2000 !important;
  box-shadow: 0 10px 30px rgba(0,0,0,.35) !important;
}

/* Animação suave para o conteúdo do drawer */
@keyframes slidein {
  from { transform: translateX(-12px); opacity: .0; }
  to   { transform: translateX(0);     opacity: 1;  }
}
[data-testid="stSidebar"] [data-testid="stExpander"] details[open] .streamlit-expanderContent{
  animation: slidein .22s ease;
}

/* =================== Altair: contorno arredondado =================== */
[data-testid="stVegaLiteChart"], [data-testid="stAltairChart"]{
  background: var(--surface) !important;
  border: 1px solid var(--border-light) !important;
  border-radius: 12px !important;
  padding: 10px !important;
}
</style>
'''

def inject_future_style(title: str = "FDex FC Stats", show_header: bool = True):
    st.markdown(FUTURE_CSS, unsafe_allow_html=True)
