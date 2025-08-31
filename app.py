import streamlit as st
import pandas as pd
import numpy as np
import altair as alt

from styles import inject_future_style
from data_cleaning import clean_base_jogadores, clean_base_time, clean_ranking

# ------------------------------ Setup ------------------------------
st.set_page_config(
    page_title="FDex FC Stats",
    layout="wide",
    initial_sidebar_state="expanded"
)
inject_future_style("FDex FC Stats", show_header=True)
alt.themes.enable('dark')

# ===== Paleta p/ gráficos =====
COLOR_BLUE = "#3B82F6"   # série "Gols esperados"
COLOR_GRAY = "#9CA3AF"   # série "reais"
CHART_BG  = "#111119"    # fundo de todos os gráficos (cinza)

# --------------------------- Helpers ---------------------------
def daily_mean(df: pd.DataFrame, cols: list[str], date_col="data"):
    """Agrupa por dia (coluna 'data') e retorna média diária para as colunas listadas."""
    if df is None or df.empty or date_col not in df.columns:
        return pd.DataFrame(columns=[date_col] + cols)
    d = df.dropna(subset=[date_col]).copy()
    if d.empty:
        return pd.DataFrame(columns=[date_col] + cols)
    for c in cols:
        if c in d.columns:
            d[c] = pd.to_numeric(d[c], errors="coerce")
    g = d.groupby(date_col, as_index=False)[cols].mean(numeric_only=True)
    return g.sort_values(date_col)

def percent_col(series: pd.Series) -> pd.Series:
    """Converte 0–1 em 0–100; se já está em %, arredonda."""
    s = pd.to_numeric(series, errors="coerce")
    if s.dropna().size and s.dropna().max() <= 1.5:
        return (s * 100).round(1)
    return s.round(1)

def style_df(df: pd.DataFrame, precision: int = 2) -> "pd.io.formats.style.Styler":
    """Tabela 100% cinza (sem verde), com zebra robusta e cabeçalhos cinza."""
    # mapa posição -> índice (evita erro quando índice não é numérico)
    pos_map = {idx: i for i, idx in enumerate(df.index)}
    def _zebra(row: pd.Series):
        i = pos_map.get(row.name, 0)
        bg = "#101216" if (i % 2) else "#13151b"
        return [f"background-color: {bg}; color: #E5E7EB; border-color: #2a2a2a;"] * len(row)

    styler = (
        df.style
          .set_table_styles([
              # Cabeçalho de coluna
              {"selector": "thead th", "props": [
                  ("background", "#1a1b21"), ("color", "#E5E7EB"),
                  ("border-bottom", "1px solid #2a2a2a"),
                  ("border-right", "1px solid #2a2a2a")
              ]},
              # Cabeçalho de linha / células em branco (pandas styler)
              {"selector": "th.row_heading", "props": [
                  ("background", "#1a1b21"), ("color", "#E5E7EB"),
                  ("border-right", "1px solid #2a2a2a")
              ]},
              {"selector": "th.blank", "props": [
                  ("background", "#1a1b21"), ("color", "#E5E7EB"),
                  ("border-right", "1px solid #2a2a2a")
              ]},
              # Células do corpo
              {"selector": "tbody td", "props": [
                  ("border-top", "1px solid #20222a"),
                  ("border-right", "1px solid #2a2a2a")
              ]},
              {"selector": "tbody tr:last-child td", "props": [
                  ("border-bottom", "1px solid #2a2a2a")
              ]},
          ])
          .apply(_zebra, axis=1)
          .format(na_rep="—", precision=precision)
    )
    # Oculta o índice quando não necessário, sem quebrar em versões antigas
    try:
        styler = styler.hide(axis="index")
    except Exception:
        pass
    return styler

def find_opponent_formation_col(df: pd.DataFrame) -> str | None:
    """Tenta descobrir a coluna de formação do adversário por nome."""
    if df is None or df.empty: return None
    cols = [c for c in df.columns if isinstance(c, str)]
    lower = {c: c.lower() for c in cols}
    for cand in ["formacao_adv","formacao_adversario","formacao_do_adversario",
                 "formação_adv","formação_adversário","formacao_oponente",
                 "opp_formacao","opponent_formacao","formation_adv","formation_opp"]:
        if cand in lower.values():
            for orig, lc in lower.items():
                if lc == cand: return orig
    hints = ("adv","advers","opon","opp","opponent")
    for orig, lc in lower.items():
        if "forma" in lc and any(h in lc for h in hints):
            return orig
    return None

# --------------------------- Navegação ---------------------------
PAGES = ["🏠 Início", "🧑‍💼 Jogadores", "🏆 Ranking", "📥 Upload"]
KEYS  = {"🏠 Início":"inicio","🧑‍💼 Jogadores":"jogadores","🏆 Ranking":"ranking","📥 Upload":"upload"}

with st.sidebar:
    st.title("FDex FC Stats")
    if "active_page" not in st.session_state:
        st.session_state.active_page = PAGES[0]
    for label in PAGES:
        is_active = (st.session_state.active_page == label)
        if st.button(label, key=f"navbtn_{KEYS[label]}", use_container_width=True, disabled=is_active):
            st.session_state.active_page = label

page = st.session_state.active_page

# ============================== Upload ==============================
def render_upload():
    st.subheader("Upload & Validação")
    up = st.file_uploader("Envie o XLSX com as abas Base_Jogadores, Base_Time e Ranking", type=["xlsx"])
    issues = []
    if up is not None:
        xls = pd.ExcelFile(up)
        needed = ["Base_Jogadores","Base_Time","Ranking"]
        miss = [s for s in needed if s not in xls.sheet_names]
        if miss:
            st.error(f"Abas faltantes: {miss}")
        else:
            bj_raw = pd.read_excel(xls, "Base_Jogadores")
            bt_raw = pd.read_excel(xls, "Base_Time")
            rk_raw = pd.read_excel(xls, "Ranking")

            bj, miss_bj, _ = clean_base_jogadores(bj_raw)
            bt, miss_bt, _, passes_fraction = clean_base_time(bt_raw)
            rk, miss_rk, _ = clean_ranking(rk_raw)

            if miss_bj: issues.append(("Base_Jogadores", f"Faltam: {miss_bj}"))
            if miss_bt: issues.append(("Base_Time", f"Faltam: {miss_bt}"))
            if miss_rk: issues.append(("Ranking", f"Faltam: {miss_rk}"))

            st.write("Pré-visualização (pós-limpeza)")
            st.dataframe(style_df(bj.head(20)), use_container_width=True)
            st.dataframe(style_df(bt.head(20)), use_container_width=True)
            st.dataframe(style_df(rk.head(20)), use_container_width=True)

            if issues:
                st.error("Inconsistências detectadas:")
                for tab, msg in issues:
                    st.write(f"**{tab}** — {msg}")
            else:
                st.session_state["df_jog"] = bj
                st.session_state["df_time"] = bt
                st.session_state["df_rank"] = rk
                st.session_state["time_passes_fraction"] = passes_fraction
                st.success("Dados carregados e validados!")

    # Botão "Limpar sessão" em vermelho (kind="primary")
    if st.button("Limpar sessão", key="upload_clear", type="primary"):
        for k in ["df_jog","df_time","df_rank","time_passes_fraction"]:
            if k in st.session_state: del st.session_state[k]
        st.success("Sessão limpa.")

# ============================ Início (Times) ============================
def render_home():
    st.subheader("Análise de Adversários")

    bt = st.session_state.get("df_time")
    if bt is None or bt.empty:
        st.info("Carregue dados na aba **Upload**.")
        return

    col_f, col_kpi = st.columns([3,7])

    # ----------------------- Filtros (esquerda) -----------------------
    with col_f:
        st.markdown("### 🔎 Buscar clube")
        all_clubs = sorted(bt["time_enfrentado"].dropna().unique().tolist()) if "time_enfrentado" in bt.columns else []
        query = st.text_input("Pesquisar clube", value="", key="home_club_search")  # borda cinza CLARA via CSS

        clubs = [c for c in all_clubs if query.lower() in str(c).lower()] if query and all_clubs else all_clubs
        club = st.selectbox(  # dropdown: fundo + borda cinza CLARA via CSS
            "Selecione um clube enfrentado",
            options=["(Todos)"] + clubs if clubs else ["(Todos)"],
            index=0,
            key="home_club_select"
        )

        # Formação (nossa) — fundo cinza, borda cinza CLARA, selecionados cinza CLARO (CSS)
        if "formacao" in bt.columns:
            formacoes = sorted(bt["formacao"].dropna().astype(str).unique().tolist())
            sel_forms = st.multiselect("Formação utilizada (nossa)", formacoes, default=formacoes, key="home_formations")
        else:
            sel_forms = []

        # Formação do adversário — detecta coluna; mesmo estilo
        opp_col = find_opponent_formation_col(bt)
        if opp_col:
            opp_forms = sorted(bt[opp_col].dropna().astype(str).unique().tolist())
            sel_opp_forms = st.multiselect("Formação do adversário", opp_forms, default=opp_forms, key="home_opp_formations")
        else:
            sel_opp_forms = []

        # Período — borda cinza CLARA via CSS
        if "data" in bt.columns and bt["data"].notna().any():
            dmin = pd.to_datetime(bt["data"].min()); dmax = pd.to_datetime(bt["data"].max())
            dsel = st.date_input("Período", (dmin, dmax), key="home_period")
            if isinstance(dsel, tuple) and len(dsel)==2:
                bt = bt[(bt["data"]>=pd.to_datetime(dsel[0])) & (bt["data"]<=pd.to_datetime(dsel[1]))]

        # aplica filtros
        if club != "(Todos)" and "time_enfrentado" in bt.columns:
            bt = bt[bt["time_enfrentado"]==club]
        if sel_forms and "formacao" in bt.columns:
            bt = bt[bt["formacao"].astype(str).isin(sel_forms)]
        if sel_opp_forms and opp_col:
            bt = bt[bt[opp_col].astype(str).isin(sel_opp_forms)]

    # ----------------------- KPIs + destaques -----------------------
    with col_kpi:
        tot = int(len(bt))
        wins = int((bt["gols_feitos"] > bt["gols_sofridos"]).sum())
        draws = int((bt["gols_feitos"] == bt["gols_sofridos"]).sum())
        losses = int((bt["gols_feitos"] < bt["gols_sofridos"]).sum())
        saldo_total = int((bt["gols_feitos"] - bt["gols_sofridos"]).sum())

        gf_total = float(bt["gols_feitos"].sum(skipna=True))
        gs_total = float(bt["gols_sofridos"].sum(skipna=True))
        xg_total = float(bt["gols_esperados"].sum(skipna=True))
        xga_total = float(bt["gols_esperados_adv"].sum(skipna=True))

        gf_mean = float(bt["gols_feitos"].mean(skipna=True))
        gs_mean = float(bt["gols_sofridos"].mean(skipna=True))
        xg_mean = float(bt["gols_esperados"].mean(skipna=True))
        xga_mean = float(bt["gols_esperados_adv"].mean(skipna=True))

        posse = bt["posse_de_bola"].mean(skipna=True)
        passes = bt["passes_certos"].mean(skipna=True)
        if st.session_state.get("time_passes_fraction", False):
            passes = passes * 100

        c1,c2,c3,c4,c5 = st.columns(5)
        c1.metric("Partidas", tot)
        c2.metric("W / D / L", f"{wins}/{draws}/{losses}", delta=f"Saldo {saldo_total:+d}")
        c3.metric("Gols feitos (total)", f"{gf_total:.0f}", delta=f"média {gf_mean:.2f}")
        c4.metric("Gols sofridos (total)", f"{gs_total:.0f}", delta=f"média {gs_mean:.2f}")
        c5.metric("Posse (média)", f"{posse:.1f}%")

        d1,d2,d3,d4 = st.columns(4)
        d1.metric("Precisão de passe", f"{passes:.1f}%")
        d2.metric("Gols esperados (total)", f"{xg_total:.1f}", delta=f"média {xg_mean:.2f}")
        d3.metric("Gols esperados do adversário (total)", f"{xga_total:.1f}", delta=f"média {xga_mean:.2f}")
        d4.metric("Saldo (total)", f"{saldo_total:+d}")

        # ----------------------- Gráficos (média por dia) -----------------------
        st.markdown("### 📈 Tendências (média por dia)")

        if "data" in bt.columns and bt["data"].notna().any():
            dm_saldo = daily_mean(bt, ["gols_feitos","gols_sofridos"], date_col="data")
            if not dm_saldo.empty:
                dm_saldo["saldo"] = dm_saldo["gols_feitos"] - dm_saldo["gols_sofridos"]
                ch_saldo = alt.Chart(dm_saldo).mark_line(point=True, color=COLOR_BLUE).encode(
                    x=alt.X("data:T", title="Data"),
                    y=alt.Y("saldo:Q", title="Saldo (média/dia)"),
                    tooltip=["data:T","gols_feitos:Q","gols_sofridos:Q","saldo:Q"]
                ).properties(title="Saldo por dia (média)", height=240, background=CHART_BG)

            dm_gols = daily_mean(bt, ["gols_feitos","gols_sofridos"], date_col="data")
            if not dm_gols.empty:
                ch_gols = (
                    alt.Chart(dm_gols)
                      .transform_fold(["gols_feitos","gols_sofridos"], as_=["Métrica","Valor"])
                      .transform_calculate(Serie="datum.Métrica == 'gols_feitos' ? 'Gols feitos' : 'Gols sofridos'")
                      .mark_line(point=True)
                      .encode(
                          x=alt.X("data:T", title="Data"),
                          y=alt.Y("Valor:Q", title="Gols (média/dia)"),
                          color=alt.Color("Serie:N",
                              scale=alt.Scale(domain=["Gols feitos","Gols sofridos"], range=[COLOR_BLUE, COLOR_GRAY]),
                              legend=alt.Legend(title=None)
                          ),
                          tooltip=["data:T","Serie:N","Valor:Q"]
                      )
                      .properties(title="Gols por dia (média) — Feitos × Sofridos", height=240, background=CHART_BG)
                )

            dm_xg2 = daily_mean(bt, ["gols_esperados","gols_feitos"], date_col="data")
            if not dm_xg2.empty:
                ch_xg_vs_gf = (
                    alt.Chart(dm_xg2)
                      .transform_fold(["gols_esperados","gols_feitos"], as_=["Métrica","Valor"])
                      .transform_calculate(Serie="datum.Métrica == 'gols_esperados' ? 'Gols esperados' : 'Gols feitos'")
                      .mark_line(point=True)
                      .encode(
                          x=alt.X("data:T", title="Data"),
                          y=alt.Y("Valor:Q", title="média/dia"),
                          color=alt.Color("Serie:N",
                              scale=alt.Scale(domain=["Gols esperados","Gols feitos"], range=[COLOR_BLUE, COLOR_GRAY]),
                              legend=alt.Legend(title=None)
                          ),
                          tooltip=["data:T","Serie:N","Valor:Q"]
                      )
                      .properties(title="Gols esperados × Gols feitos (média/dia)", height=240, background=CHART_BG)
                )

            dm_xga2 = daily_mean(bt, ["gols_esperados_adv","gols_sofridos"], date_col="data")
            if not dm_xga2.empty:
                ch_xga_vs_gs = (
                    alt.Chart(dm_xga2)
                      .transform_fold(["gols_esperados_adv","gols_sofridos"], as_=["Métrica","Valor"])
                      .transform_calculate(Serie="datum.Métrica == 'gols_esperados_adv' ? 'Gols esperados do adversário' : 'Gols sofridos'")
                      .mark_line(point=True)
                      .encode(
                          x=alt.X("data:T", title="Data"),
                          y=alt.Y("Valor:Q", title="média/dia"),
                          color=alt.Color("Serie:N",
                              scale=alt.Scale(domain=["Gols esperados do adversário","Gols sofridos"], range=[COLOR_BLUE, COLOR_GRAY]),
                              legend=alt.Legend(title=None)
                          ),
                          tooltip=["data:T","Serie:N","Valor:Q"]
                      )
                      .properties(title="Gols esperados do adversário × Gols sofridos (média/dia)", height=240, background=CHART_BG)
                )

            g1c1, g1c2 = st.columns(2)
            g2c1, g2c2 = st.columns(2)
            if 'ch_saldo' in locals():       g1c1.altair_chart(ch_saldo, use_container_width=True)
            if 'ch_gols'  in locals():       g1c2.altair_chart(ch_gols,  use_container_width=True)
            if 'ch_xg_vs_gf' in locals():    g2c1.altair_chart(ch_xg_vs_gf, use_container_width=True)
            if 'ch_xga_vs_gs' in locals():   g2c2.altair_chart(ch_xga_vs_gs, use_container_width=True)

        # ----------------------- Tabela de médias por jogo (100% cinza) -----------------------
        st.markdown("### 📊 Características — médias por jogo")
        agg = bt.agg({
            "gols_feitos":"mean",
            "gols_sofridos":"mean",
            "posse_de_bola":"mean",
            "passes_certos":"mean",
            "gols_esperados":"mean",
            "gols_esperados_adv":"mean",
        }).rename({
            "gols_feitos": "Gols feitos",
            "gols_sofridos": "Gols sofridos",
            "posse_de_bola": "Posse de bola (%)",
            "passes_certos": "Precisão de passe (%)",
            "gols_esperados": "Gols esperados",
            "gols_esperados_adv": "Gols esperados do adversário",
        }).to_frame(name="média_por_jogo")
        if st.session_state.get("time_passes_fraction", False):
            agg.loc["Precisão de passe (%)","média_por_jogo"] = agg.loc["Precisão de passe (%)","média_por_jogo"]*100
        st.dataframe(style_df(agg.T, precision=2), use_container_width=True)

# ============================== Jogadores ==============================
def render_players():
    st.subheader("Jogadores — Filtros, KPIs e Evolução (média por dia)")

    bj = st.session_state.get("df_jog")
    if bj is None or bj.empty:
        st.info("Carregue dados na aba **Upload**.")
        return

    col_f, col_main = st.columns([3,9])
    with col_f:
        st.markdown("### 🎛️ Filtros")
        if "data" in bj.columns and bj["data"].notna().any():
            dmin = pd.to_datetime(bj["data"].min()); dmax = pd.to_datetime(bj["data"].max())
            dsel = st.date_input("Período", (dmin, dmax), key="players_period")  # borda cinza CLARA via CSS
            if isinstance(dsel, tuple) and len(dsel)==2:
                bj_f = bj[(bj["data"]>=pd.to_datetime(dsel[0])) & (bj["data"]<=pd.to_datetime(dsel[1]))]
            else:
                bj_f = bj.copy()
        else:
            bj_f = bj.copy()

        posicoes = sorted([x for x in bj_f["posicao"].dropna().unique().tolist()])
        # fundo cinza, borda cinza CLARA, selecionado cinza CLARO (CSS)
        sel_pos = st.multiselect("Posições", posicoes, default=posicoes, key="players_positions")

        jogs = sorted([x for x in bj_f["jogador"].dropna().unique().tolist()])
        # dropdown Jogadores: fundo cinza + borda cinza CLARA (CSS)
        sel_jogs = st.multiselect("Jogadores", jogs, key="players_names")

    with col_main:
        df = bj_f.copy()
        if sel_pos:  df = df[df["posicao"].isin(sel_pos)]
        if sel_jogs: df = df[df["jogador"].isin(sel_jogs)]

        for c in ["nota","gols","assistencias","precisao_passe","taxa_drible","motm","clean_sheet","posse_ganha","posse_perda"]:
            if c in df.columns: df[c] = pd.to_numeric(df[c], errors="coerce")

        if {"posse_ganha","posse_perda"}.issubset(df.columns):
            df["posse_liquida"] = df["posse_ganha"].fillna(0) - df["posse_perda"].fillna(0)
        else:
            df["posse_liquida"] = np.nan

        df["_partida"] = 1

        partidas = int(df.shape[0])
        gols_tot = int(df["gols"].sum(skipna=True)) if "gols" in df else 0
        ast_tot  = int(df["assistencias"].sum(skipna=True)) if "assistencias" in df else 0

        kpi_total = {
            "Partidas": partidas,
            "Gols / partida": round((gols_tot/partidas) if partidas else 0.0, 2),
            "Assistências / partida": round((ast_tot/partidas) if partidas else 0.0, 2),
            "Nota média": round(df["nota"].mean(skipna=True), 2) if "nota" in df else np.nan,
            "Precisão passe (%)": float(percent_col(df["precisao_passe"]).mean(skipna=True)) if "precisao_passe" in df else np.nan,
            "Taxa drible (%)": float(percent_col(df["taxa_drible"]).mean(skipna=True)) if "taxa_drible" in df else np.nan,
            "Posse líquida média": round(df["posse_liquida"].mean(skipna=True), 2),
        }

        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Partidas", kpi_total["Partidas"])
        c2.metric("Gols / partida", f'{kpi_total["Gols / partida"]:.2f}')
        c3.metric("Assistências / partida", f'{kpi_total["Assistências / partida"]:.2f}')
        c4.metric("Nota média", f'{kpi_total["Nota média"] if kpi_total["Nota média"]==kpi_total["Nota média"] else 0:.2f}')

        c5,c6,c7 = st.columns(3)
        c5.metric("Precisão passe", f'{kpi_total["Precisão passe (%)"] if kpi_total["Precisão passe (%)"]==kpi_total["Precisão passe (%)"] else 0:.1f}%')
        c6.metric("Taxa drible", f'{kpi_total["Taxa drible (%)"] if kpi_total["Taxa drible (%)"]==kpi_total["Taxa drible (%)"] else 0:.1f}%')
        c7.metric("Posse líquida (média)", f'{kpi_total["Posse líquida média"] if kpi_total["Posse líquida média"]==kpi_total["Posse líquida média"] else 0:.2f}')

        # Tabela filtrável 100% cinza (títulos coluna/linha cinza)
        agg = (
            df.groupby(["jogador","posicao"], dropna=False).agg(
                Nota_media    = ("nota", "mean"),
                Gols          = ("gols", "sum"),
                Assistencias  = ("assistencias", "sum"),
                MOTM          = ("motm", "sum"),
                Clean_Sheet   = ("clean_sheet", "sum"),
                Precisao_passe= ("precisao_passe", "mean"),
                Taxa_drible   = ("taxa_drible", "mean"),
                Posse_liquida = ("posse_liquida", "mean"),
                Partidas      = ("_partida", "sum"),
            ).reset_index()
        )
        for col in ["Precisao_passe","Taxa_drible"]:
            if col in agg.columns and agg[col].dropna().size and agg[col].dropna().max() <= 1.5:
                agg[col] = agg[col] * 100
        agg["Nota_media"] = agg["Nota_media"].round(2)

        st.markdown("### 📋 Tabela filtrável")
        st.dataframe(
            style_df(agg.sort_values(["Nota_media","Gols","Assistencias"], ascending=[False, False, False])),
            use_container_width=True
        )

        # Evolução (média diária) – gráficos fundo cinza
        if len(sel_jogs) == 1:
            pj = sel_jogs[0]
            st.markdown(f"### 📈 Evolução por dia — {pj} (média diária)")
            df_pj = df[df["jogador"]==pj].copy()
            if "taxa_drible" in df_pj.columns:
                df_pj["taxa_drible"] = percent_col(df_pj["taxa_drible"])
            if "precisao_passe" in df_pj.columns:
                df_pj["precisao_passe"] = percent_col(df_pj["precisao_passe"])
            metrics = ["nota","taxa_drible","precisao_passe","posse_liquida"]
            dm = daily_mean(df_pj, metrics, date_col="data")

            base = alt.Chart(dm).encode(x=alt.X("data:T", title="Data"))
            charts = []
            charts.append(base.mark_line(point=True, color=COLOR_BLUE).encode(
                y=alt.Y("nota:Q", title="Nota"),
                tooltip=["data:T","nota:Q"]
            ).properties(title="Evolução da Nota", height=240, background=CHART_BG))
            charts.append(base.mark_line(point=True, color=COLOR_BLUE).encode(
                y=alt.Y("taxa_drible:Q", title="% Dribles"),
                tooltip=["data:T","taxa_drible:Q"]
            ).properties(title="Evolução de % Dribles", height=240, background=CHART_BG))
            charts.append(base.mark_line(point=True, color=COLOR_BLUE).encode(
                y=alt.Y("precisao_passe:Q", title="% Precisão de passe"),
                tooltip=["data:T","precisao_passe:Q"]
            ).properties(title="Evolução de % Precisão de passe", height=240, background=CHART_BG))
            charts.append(base.mark_line(point=True, color=COLOR_BLUE).encode(
                y=alt.Y("posse_liquida:Q", title="Posse líquida (ganha - perda)"),
                tooltip=["data:T","posse_liquida:Q"]
            ).properties(title="Evolução de Posse Líquida", height=240, background=CHART_BG))

            r1c1, r1c2 = st.columns(2)
            r2c1, r2c2 = st.columns(2)
            r1c1.altair_chart(charts[0], use_container_width=True)
            r1c2.altair_chart(charts[1], use_container_width=True)
            r2c1.altair_chart(charts[2], use_container_width=True)
            r2c2.altair_chart(charts[3], use_container_width=True)

# ================================ Ranking ===============================
def render_ranking():
    st.subheader("Ranking & Time Ideal")

    bj = st.session_state.get("df_jog")
    bt = st.session_state.get("df_time")
    if bj is None or bj.empty or bt is None or bt.empty:
        st.info("Carregue dados na aba **Upload**.")
        return

    tmp = bj.copy()
    for c in ["nota","gols","assistencias","precisao_passe","taxa_drible","motm","clean_sheet"]:
        if c in tmp.columns: tmp[c] = pd.to_numeric(tmp[c], errors="coerce")

    # Ranking – tabela 100% cinza
    rank = (
        tmp.groupby(["jogador","posicao"], dropna=False)
           .agg(Nota_media=("nota","mean"), Partidas=("nota","count"))
           .reset_index()
           .sort_values("Nota_media", ascending=False)
    )
    st.dataframe(style_df(rank), use_container_width=True)

    # Time ideal em TABELA (também cinza)
    st.markdown("### 🧠 Time ideal (formação sugerida e XI em tabela)")
    bt2 = bt.copy()
    bt2["saldo"] = bt2["gols_feitos"] - bt2["gols_sofridos"]
    form_stats = bt2.groupby("formacao").agg(jogos=("saldo","count"), saldo_medio=("saldo","mean")).reset_index()
    form_stats = form_stats.sort_values(["saldo_medio","jogos"], ascending=[False, False])
    best_form = form_stats.iloc[0]["formacao"] if not form_stats.empty else "4-2-3-1"
    st.write(f"**Formação sugerida:** {best_form} (critério: maior saldo médio; desempate por nº de jogos)")

    FORM_SLOTS = {
        "4-2-3-1": ["GOL","LD","ZAG","ZAG","LE","VOL","VOL","MD","MEI","ME","ATA"],
        "4-3-3":   ["GOL","LD","ZAG","ZAG","LE","VOL","MEI","MEI","MD","ME","ATA"],
        "4-4-2":   ["GOL","LD","ZAG","ZAG","LE","MD","VOL","VOL","ME","ATA","ATA"],
    }
    slots = FORM_SLOTS.get(str(best_form), FORM_SLOTS["4-2-3-1"])

    PREF = ["ATA","MEI","MD","ME","VOL","LD","LE","ZAG","GOL"]
    pos_rank = {p:i for i,p in enumerate(PREF)}

    agg = (
        tmp.groupby(["jogador","posicao"], dropna=False)
           .agg(nota=("nota","mean"))
           .reset_index()
    )

    def candidates_for(slot):
        prim = agg[agg["posicao"]==slot].copy()
        if len(prim): return prim
        families = {
            "ATA": ["MEI","MD","ME"],
            "MEI": ["MD","ME","VOL"],
            "MD":  ["MEI","ME"],
            "ME":  ["MEI","MD"],
            "VOL": ["MEI","ZAG"],
            "LD":  ["ZAG"],
            "LE":  ["ZAG"],
            "ZAG": ["LD","LE"],
            "GOL": [],
        }
        fb = families.get(slot, [])
        return agg[agg["posicao"].isin([slot]+fb)].copy()

    chosen = set()
    rows = []
    for slot in slots:
        cand = candidates_for(slot)
        if cand.empty:
            rows.append({"Posição":slot, "Jogador":"—", "Posição de origem":"—", "Nota média":np.nan})
            continue
        cand["pref"] = cand["posicao"].map(lambda p: pos_rank.get(p, 999))
        cand = cand.sort_values(["nota","pref"], ascending=[False, True])
        player = None
        for _, row in cand.iterrows():
            if row["jogador"] not in chosen:
                player = row; break
        if player is None:
            player = cand.iloc[0]
        chosen.add(player["jogador"])
        rows.append({
            "Posição": slot,
            "Jogador": str(player["jogador"]),
            "Posição de origem": str(player["posicao"]),
            "Nota média": round(float(player["nota"]), 2) if pd.notna(player["nota"]) else np.nan
        })

    lineup_df = pd.DataFrame(rows)
    st.dataframe(style_df(lineup_df), use_container_width=True)

# ------------------------------ Router ------------------------------
if page == "📥 Upload":
    render_upload()
elif page == "🏠 Início":
    render_home()
elif page == "🧑‍💼 Jogadores":
    render_players()
elif page == "🏆 Ranking":
    render_ranking()
