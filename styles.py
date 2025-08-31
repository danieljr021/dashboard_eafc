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
  --border: #2a2a2a;           /* cinza médio */
  --border-light: #3b3f46;     /* cinza um pouco mais claro (pedidos) */
  --chip: #2f3540;             /* tag/selecionado */
  --chip-light: #3b4252;       /* tag/selecionado (mais claro) */
  --blue: #3B82F6;             /* destaque */
  --danger: #B91C1C;           /* vermelho (btn primário) */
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
  height: 56px !important;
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
  margin-top: 64px !important;
  padding-top: .8rem !important;
}

/* ===== DataFrames: moldura (cores das células via Styler) ===== */
.stDataFrame, .stTable {
  border-radius: 12px; overflow: hidden;
  border: 1px solid rgba(255,255,255,0.06);
}

/* ===== Menu lateral como "caixas" (botões) ===== */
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
/* TextInput (Pesquisar clube) – borda CINZA MAIS CLARA */
[data-testid="stTextInput"] input{
  background-color: var(--surface) !important;
  color: var(--text) !important;
  border: 1px solid var(--border-light) !important;    /* pedido */
  box-shadow: none !important;
}

/* DateInput (campo + popover) – borda CINZA MAIS CLARA */
[data-testid="stDateInput"] input{
  background-color: var(--surface) !important;
  color: var(--text) !important;
  border: 1px solid var(--border-light) !important;    /* pedido */
  box-shadow: none !important;
}
[data-testid="stDateInput"] [role="dialog"],
[data-testid="stDateInput"] [data-baseweb="calendar"]{
  background: var(--panel) !important;
  color: var(--text) !important;
  border: 1px solid var(--border-light) !important;    /* pedido */
}

/* Selectbox / Multiselect (dropdowns) – fundo cinza + borda cinza CLARA */
[data-baseweb="select"]{
  background: var(--surface) !important;
  color: var(--text) !important;
}
[data-baseweb="select"] div[role="combobox"]{
  background: var(--surface) !important;
  color: var(--text) !important;
  border: 1px solid var(--border-light) !important;    /* pedido */
  box-shadow: none !important;
}
/* Itens do menu */
[data-baseweb="select"] [role="listbox"]{
  background: var(--panel) !important;
  color: var(--text) !important;
  border: 1px solid var(--border) !important;
}
[data-baseweb="select"] li[aria-selected="true"]{
  background-color: var(--chip-light) !important;      /* selecionado: cinza claro (pedido) */
  color: var(--text) !important;
}
[data-baseweb="select"] li:hover{
  background-color: var(--chip) !important;
}

/* Tags/Chips de selecionados (multiselect) – CINZA */
[data-baseweb="tag"]{
  background-color: var(--chip) !important;
  color: var(--text) !important;
  border-color: var(--border-light) !important;        /* borda clara (pedido) */
}

/* Checkbox / Slider sem verde */
input[type="checkbox"], input[type="radio"], input[type="range"] {
  accent-color: var(--muted) !important;
}

/* Tabs (se existir) */
[data-testid="stTabs"] button {
  background: var(--panel) !important; color: var(--text) !important;
  border: 1px solid var(--border-light) !important;
}
[data-testid="stTabs"] button[aria-selected="true"] {
  border-color: var(--border-light) !important; background: var(--surface) !important;
}

/* =================== File Uploader (dropzone cinza) =================== */
[data-testid="stFileUploaderDropzone"],
[data-testid="stFileUploader"] section{
  background: var(--surface) !important;
  color: var(--text) !important;
  border: 1px dashed var(--border-light) !important;
}
[data-testid="stFileUploader"] p, [data-testid="stFileUploader"] label{
  color: var(--text) !important;
}

/* ===== Botões "primary" (Limpar sessão) em VERMELHO ===== */
.stButton > button[kind="primary"]{
  background: var(--danger) !important;
  border-color: #DC2626 !important;
  color: #fff !important;
}
.stButton > button[kind="primary"]:hover{
  background: #991B1B !important;
  border-color: #EF4444 !important;
}
</style>
'''

def inject_future_style(title: str = "FDex FC Stats", show_header: bool = True):
    st.markdown(FUTURE_CSS, unsafe_allow_html=True)
