import pandas as pd
import streamlit as st
import plotly.express as px
import matplotlib.pyplot as plt
import seaborn as sns


#CONFIGURAZIONE PAGINA STREAMLIT

st.set_page_config(
    page_title="Dashboard Vendite Negozio Online",
    layout="wide"
)

st.title("Dashboard Vendite e Redditività")
st.write("Analisi interattiva di vendite, profitti e sottocategorie")



# CARICAMENTO DATI

df = pd.read_csv("sales_data.csv")

# Mostro le prime righe solo per controllo
st.subheader("Anteprima dataset")
st.dataframe(df.head())


# PULIZIA DATI

# Converto le colonne data in datetime

df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
df["Ship Date"] = pd.to_datetime(df["Ship Date"], errors="coerce")

# Controllo valori nulli
st.subheader("Valori nulli per colonna")
st.write(df.isnull().sum())

# Controllo duplicati
duplicati = df.duplicated().sum()
st.subheader("Righe duplicate")
st.write("Numero duplicati trovati:", duplicati)

# Elimino i duplicati
df = df.drop_duplicates()

# Creo la colonna Year prendendo l'anno da Order Date
df["Year"] = df["Order Date"].dt.year

# Elimino righe senza anno, così evito problemi nei grafici
df = df.dropna(subset=["Year"])

# Converto Year in intero
df["Year"] = df["Year"].astype(int)


#SIDEBAR CON FILTRI

st.sidebar.header("Filtri")

# Filtro anno
anni_disponibili = sorted(df["Year"].dropna().unique())
anni_selezionati = st.sidebar.multiselect(
    "Seleziona anno",
    options=anni_disponibili,
    default=anni_disponibili
)

# Filtro regione
regioni_disponibili = sorted(df["Region"].dropna().unique())
regioni_selezionate = st.sidebar.multiselect(
    "Seleziona regioni",
    options=regioni_disponibili,
    default=regioni_disponibili
)

# Filtro categoria
categorie_disponibili = sorted(df["Category"].dropna().unique())
categorie_selezionate = st.sidebar.multiselect(
    "Seleziona categorie",
    options=categorie_disponibili,
    default=categorie_disponibili
)

# Applico i filtri
df_filtrato = df[
    (df["Year"].isin(anni_selezionati)) &
    (df["Region"].isin(regioni_selezionate)) &
    (df["Category"].isin(categorie_selezionate))
]

# Controllo se dopo i filtri ci sono dati
if df_filtrato.empty:
    st.warning("Nessun dato disponibile con questi filtri.")
    st.stop()


# KPI PRINCIPALI

st.subheader("Indicatori principali")

tot_vendite = df_filtrato["Sales"].sum()
tot_profitto = df_filtrato["Profit"].sum()
tot_quantita = df_filtrato["Quantity"].sum()

col1, col2, col3 = st.columns(3)

col1.metric("Vendite totali", f"{tot_vendite:,.2f} €")
col2.metric("Profitto totale", f"{tot_profitto:,.2f} €")
col3.metric("Quantità totale venduta", f"{int(tot_quantita)}")


# TOTALE VENDITE E PROFITTI PER ANNO

st.subheader("Vendite e profitti per anno")

# Raggruppo per anno e sommo vendite e profitti
year_summary = df_filtrato.groupby("Year")[["Sales", "Profit"]].sum().reset_index()

# Creo due grafici affiancati
col4, col5 = st.columns(2)

with col4:
    fig_sales_year = px.bar(
        year_summary,
        x="Year",
        y="Sales",
        title="Vendite totali per anno",
        text_auto=True
    )
    st.plotly_chart(fig_sales_year, use_container_width=True)

with col5:
    fig_profit_year = px.bar(
        year_summary,
        x="Year",
        y="Profit",
        title="Profitti totali per anno",
        text_auto=True
    )
    st.plotly_chart(fig_profit_year, use_container_width=True)


# TOP 5 SOTTOCATEGORIE PIÙ VENDUTE

st.subheader("Top 5 sottocategorie più vendute")

# Raggruppo per sottocategoria e sommo le vendite
top_subcategories = (
    df_filtrato.groupby("Sub-Category")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(5)
    .reset_index()
)

fig_top_sub = px.bar(
    top_subcategories,
    x="Sub-Category",
    y="Sales",
    title="Top 5 sottocategorie per vendite",
    text_auto=True
)

st.plotly_chart(fig_top_sub, use_container_width=True)


# HEATMAP VENDITE PER REGION E CATEGORY

st.subheader("Heatmap vendite per Region e Category")

# Creo tabella pivot
pivot_sales = df_filtrato.pivot_table(
    values="Sales",
    index="Region",
    columns="Category",
    aggfunc="sum",
    fill_value=0
)

# Creo figura matplotlib
fig, ax = plt.subplots(figsize=(8, 4))

# heatmap con seaborn
sns.heatmap(
    pivot_sales,
    annot=True,      # scrivo i valori dentro le celle
    fmt=".0f",       # formato numerico senza decimali
    cmap="YlGnBu",
    ax=ax
)

ax.set_title("Vendite per Region e Category")
ax.set_xlabel("Category")
ax.set_ylabel("Region")

# Mostro in streamlit
st.pyplot(fig)


# Mappa interattiva delle vendite

st.subheader("Mappa interattiva delle vendite")


# Raggruppo le vendite per stato
state_sales = df_filtrato.groupby("State")["Sales"].sum().reset_index()

# Creo mappa choropleth degli USA
fig_map = px.choropleth(
    state_sales,
    locations="State",
    locationmode="USA-states",
    color="Sales",
    scope="usa",
    title="Vendite per Stato",
    color_continuous_scale="Blues"
)

st.plotly_chart(fig_map, use_container_width=True)

#SCATTER PLOT: SALES VS PROFIT

st.subheader("Relazione tra vendite e profitto")

fig_scatter = px.scatter(
    df_filtrato,
    x="Sales",
    y="Profit",
    color="Category",
    size="Quantity",
    hover_data=["Sub-Category", "Region", "State"],
    title="Vendite vs Profitto"
)

st.plotly_chart(fig_scatter, use_container_width=True)


#TABELLA FINALE FILTRATA

st.subheader("Tabella dati filtrati")
st.dataframe(df_filtrato)