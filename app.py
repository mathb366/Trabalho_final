import os
import json
import numpy as np
import pandas as pd
import plotly.express as px
from scipy import stats
import streamlit as st

st.set_page_config(
    page_title="Criminalidade Municipal e Analfabetismo",
    page_icon="📊",
    layout="wide",
)

st.set_page_config(
    page_title="Segurança Pública e Educação | 2022",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "outputs")

@st.cache_data
def carregar_dados(base_dir: str):
    path_mun_nat_csv = os.path.join(base_dir, "df_mun_natureza.csv")
    path_final_csv = os.path.join(base_dir, "df_final.csv")
    path_mun_ind_csv = os.path.join(base_dir, "municipios_indicadores.csv")

    if os.path.exists(path_mun_nat_csv):
        df_mun_nat = pd.read_csv(path_mun_nat_csv)
    
    else:
        df_mun_nat = pd.DataFrame()

    if os.path.exists(path_final_csv):
        df_final = pd.read_csv(path_final_csv)
    
    else:
        df_final = pd.DataFrame()

    if os.path.exists(path_mun_ind_csv):
        df_mun_ind = pd.read_csv(path_mun_ind_csv)
    
    else:
        df_mun_ind = pd.DataFrame()

    if df_mun_nat.empty and not df_final.empty:
        df_tmp = df_final.copy()

        if "ano" in df_tmp.columns:
            df_tmp["ano"] = pd.to_numeric(df_tmp["ano"], errors="coerce")
            df_tmp = df_tmp[df_tmp["ano"] == 2022]

        if "municipio" not in df_tmp.columns and "municipio_norm" in df_tmp.columns:
            df_tmp["municipio"] = df_tmp["municipio_norm"]

        if "uf" not in df_tmp.columns and "uf_norm" in df_tmp.columns:
            df_tmp["uf"] = df_tmp["uf_norm"]

        if "populacao" not in df_tmp.columns and "populacao_valida" in df_tmp.columns:
            df_tmp["populacao"] = df_tmp["populacao_valida"]

        df_mun_nat = (
            df_tmp.groupby(
                ["codigo_ibge", "municipio", "uf", "natureza"],
                as_index=False,
                dropna=False
            )
            .agg(
                populacao_media=("populacao", "first"),
                ocorrencias_total=("ocorrencias", "sum"),
                taxa_100k_mediana=("taxa_100k", "median"),
                taxa_100k_media=("taxa_100k", "mean"),
                taxa_analfabetismo=("taxa_analfabetismo", "first"),
            )
        )

        df_mun_nat["faixa_porte_medio"] = pd.cut(
            df_mun_nat["populacao_media"],
            bins=[-np.inf, 20_000, 100_000, np.inf],
            labels=["Pequeno (<=20k)", "Médio (20k-100k)", "Grande (>100k)"],
        ).astype(str)

    if not df_mun_nat.empty and "faixa_porte_medio" in df_mun_nat.columns:
        df_mun_nat["faixa_porte_medio"] = (
            df_mun_nat["faixa_porte_medio"]
            .replace({"nan": "Não informado", "None": "Não informado"})
            .fillna("Não informado")
        )

    for col_num in [
        "populacao_media",
        "ocorrencias_total",
        "taxa_100k_mediana",
        "taxa_100k_media",
        "taxa_analfabetismo",
        "anos_observados",
    ]:
        if not df_mun_nat.empty and col_num in df_mun_nat.columns:
            df_mun_nat[col_num] = pd.to_numeric(df_mun_nat[col_num], errors="coerce")

    return df_mun_nat, df_final, df_mun_ind


df_mun_nat, df_final, df_mun_ind = carregar_dados(OUTPUT_DIR)

st.title("Criminalidade Municipal e Taxa de Analfabetismo (15+ anos)")
st.caption(
    "Taxas por 100 mil habitantes calculadas com a população de referência municipal."
)

if df_mun_nat.empty and df_final.empty:
    st.error(
        f"Nenhuma base processada encontrada em '{OUTPUT_DIR}'. "
        "Execute primeiro todas as células do notebook 'notebook_corrigido.ipynb' para gerar os arquivos em outputs/."
    )
    st.stop()

if not df_mun_ind.empty and "taxa_analfabetismo" in df_mun_ind.columns:
    sem_alf = df_mun_ind[df_mun_ind["taxa_analfabetismo"].isna()]
    
    if len(sem_alf) > 0:
        with st.expander(f"Municípios da referência sem taxa de analfabetismo ({len(sem_alf)})"):
            cols_vis = [c for c in ["codigo_ibge", "municipio", "uf", "chave_mun_uf"] if c in sem_alf.columns]
            st.dataframe(sem_alf[cols_vis], use_container_width=True)

st.sidebar.header("Filtros")
naturezas_disponiveis = sorted(df_mun_nat["natureza"].dropna().unique().tolist())

if not naturezas_disponiveis:
    st.warning("Nenhuma natureza de ocorrência disponível na base carregada.")
    st.stop()

natureza_sel = st.sidebar.selectbox("Natureza da ocorrência", options=naturezas_disponiveis)

ufs_disponiveis = sorted(df_mun_nat["uf"].dropna().unique().tolist()) if "uf" in df_mun_nat.columns else []
uf_sel = st.sidebar.multiselect("UF(s)", options=ufs_disponiveis, default=[])

metrica_taxa_label = "Taxa em 2022"
col_taxa_mun = "taxa_100k_mediana"

escala_log = st.sidebar.checkbox(
    "Escala logarítmica no eixo Y (apenas valores > 0)",
    value=False,
    help="Útil quando há grande concentração de taxas baixas/zero e poucos municípios com taxas muito altas.",
)

df_nat = df_mun_nat[df_mun_nat["natureza"] == natureza_sel].copy()

st.divider()
st.header("Visão geral")

if not df_nat.empty:

    total_municipios = df_nat["codigo_ibge"].nunique()

    total_ocorrencias = df_nat["ocorrencias_total"].sum()

    taxa_mediana = df_nat["taxa_100k_mediana"].median()

    analfabetismo_mediano = df_nat["taxa_analfabetismo"].median()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Municípios analisados",
        f"{total_municipios:,}".replace(",", ".")
    )

    col2.metric(
        "Ocorrências registradas",
        f"{total_ocorrencias:,.0f}".replace(",", ".")
    )

    col3.metric(
        "Taxa mediana por 100 mil",
        f"{taxa_mediana:.2f}" if pd.notna(taxa_mediana) else "N/D"
    )

    col4.metric(
        "Analfabetismo mediano",
        f"{analfabetismo_mediano:.2f}%"
        if pd.notna(analfabetismo_mediano) else "N/D"
    )

else:
    st.warning("Nenhum município encontrado para os filtros selecionados.")

if uf_sel and "uf" in df_nat.columns:
    df_nat = df_nat[df_nat["uf"].isin(uf_sel)]

df_valido = df_nat[[col_taxa_mun, "taxa_analfabetismo"]].dropna()

if len(df_valido) >= 3:
    rho, p_val = stats.spearmanr(df_valido[col_taxa_mun], df_valido["taxa_analfabetismo"])

else:
    rho, p_val = np.nan, np.nan

n_zero_ou_neg = int((df_valido[col_taxa_mun] <= 0).sum()) if not df_valido.empty else 0
n_positivos = int((df_valido[col_taxa_mun] > 0).sum()) if not df_valido.empty else 0

col1, col2, col3, col4 = st.columns(4)

col1.metric("Municípios analisados", f"{len(df_valido):,}".replace(",", "."))

col2.metric(
    "Mediana da taxa (100k)",
    f"{df_valido[col_taxa_mun].median():.2f}" if len(df_valido) > 0 else "—",
)

col3.metric("Spearman (ρ)", f"{rho:.4f}" if pd.notna(rho) else "—")

col4.metric("p-valor", f"{p_val:.4e}" if pd.notna(p_val) else "—")

if len(df_valido) > 0 and n_zero_ou_neg > 0:
    st.info(
        f"Para **{natureza_sel}**, **{n_zero_ou_neg}** de **{len(df_valido)}** municípios têm taxa igual a 0 "
        f"(apenas **{n_positivos}** têm taxa > 0). Por isso, o eixo Y fica achatado em 0 quando há poucos casos ou valores muito altos."
    )

st.divider()

col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    st.subheader("Distribuição da taxa por 100k (por porte)")
    
    if not df_nat.empty and "faixa_porte_medio" in df_nat.columns:
        df_box = df_nat.dropna(subset=[col_taxa_mun]).copy()
        
        if escala_log:
            df_box = df_box[df_box[col_taxa_mun] > 0]

        if df_box.empty:
            st.warning("Sem valores positivos para exibir em escala logarítmica.")
        
        else:
            ordem_porte = [
                p
                for p in ["Pequeno (<=20k)", "Médio (20k-100k)", "Grande (>100k)", "Não informado"]
                if p in df_box["faixa_porte_medio"].unique()
            ]
            fig_box = px.box(
                df_box,
                x="faixa_porte_medio",
                y=col_taxa_mun,
                points="outliers",
                log_y=escala_log,
                category_orders={"faixa_porte_medio": ordem_porte} if ordem_porte else None,
                labels={
                    "faixa_porte_medio": "Porte populacional",
                    col_taxa_mun: f"{metrica_taxa_label} (por 100 mil hab.)",
                },
            )
            st.plotly_chart(fig_box, use_container_width=True)

with col_graf2:
    st.subheader("Taxa de analfabetismo vs. taxa por 100k")
    
    if not df_nat.empty:
        df_scat = df_nat.dropna(subset=["taxa_analfabetismo", col_taxa_mun]).copy()
        if escala_log:
            df_scat = df_scat[df_scat[col_taxa_mun] > 0]

        if df_scat.empty:
            st.warning("Sem valores válidos para exibir no gráfico de dispersão.")
        
        else:
            hover_cols = [c for c in ["municipio", "uf", "populacao_media", "ocorrencias_total"] if c in df_scat.columns]
            fig_scat = px.scatter(
                df_scat,
                x="taxa_analfabetismo",
                y=col_taxa_mun,
                hover_data=hover_cols,
                opacity=0.65,
                log_y=escala_log,
                labels={
                    "taxa_analfabetismo": "Taxa de analfabetismo - 15+ anos (%)",
                    col_taxa_mun: f"{metrica_taxa_label} (por 100 mil hab.)",
                },
            )
            st.plotly_chart(fig_scat, use_container_width=True)

st.subheader("Dados municipais filtrados")

cols_tabela = [
    c
    for c in [
        "codigo_ibge",
        "municipio",
        "uf",
        "faixa_porte_medio",
        "populacao_media",
        "ocorrencias_total",
        "taxa_100k_mediana",
        "taxa_100k_media",
        "taxa_analfabetismo",
        "anos_observados",
    ]
    if c in df_nat.columns
]

st.dataframe(df_nat[cols_tabela].sort_values(col_taxa_mun, ascending=False), use_container_width=True)
