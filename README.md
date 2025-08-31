# EA FC Squad Stats (Streamlit)

Dashboard local para análise de partidas e jogadores, com upload de XLSX contendo as abas **Base_Jogadores**, **Base_Time** e **Ranking**. 
Inclui limpeza de dados, normalização de cabeçalhos, padronização de percentuais e páginas de **Visão Geral**, **Jogadores** e **Ranking**.

## Requisitos
- Python 3.10+ (recomendado 3.11)
- pip

## Instalação
```bash
# 1) clone ou descompacte este projeto
cd ea-fc-squad-stats

# 2) crie um ambiente virtual
python -m venv .venv
# (Windows PowerShell)
.\.venv\Scripts\Activate.ps1
# (macOS/Linux)
source .venv/bin/activate

# 3) instale as dependências
pip install -r requirements.txt

# 4) rode o app
streamlit run app.py
```

Abra o link local que o Streamlit mostrar (geralmente http://localhost:8501).

## Como usar
1. Na página **Upload & Validação**, envie o seu arquivo `.xlsx` com as abas **Base_Jogadores**, **Base_Time** e **Ranking**.
2. Confira a prévia dos dados já **normalizados** (sem acentos, minúsculos, com `_`).
3. Se houver **inconsistências** (datas inválidas, tokens de erro), baixe o `erros_validacao.csv`, corrija e reenvie.
4. Navegue pelas páginas **Visão Geral**, **Jogadores** e **Ranking**.

## Dicas
- Cabeçalhos com acento (ex.: `Posição`) viram `posicao` automaticamente.
- Colunas `Unnamed:*` e `Media_data` são ignoradas para evitar quebras.
- Percentuais detectados em 0–1 são exibidos em %.
- Se quiser, gere **modelos CSV** com os headers corretos no topo da página de Upload.

## Estrutura
```
ea-fc-squad-stats/
├── app.py
├── data_cleaning.py
├── requirements.txt
├── .streamlit/
│   └── config.toml
└── pages/
    ├── 00_Upload.py
    ├── 10_Visao_Geral.py
    ├── 20_Jogadores.py
    └── 30_Ranking.py
```
