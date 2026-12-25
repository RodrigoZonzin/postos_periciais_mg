
import streamlit as st
import pandas as pd
import geopandas as gpd
import folium

from streamlit_folium import st_folium
from folium.plugins import Fullscreen, MiniMap


# ==========================================
# 1. CONFIGURAÇÃO
# ==========================================

st.set_page_config(
    page_title="Postos de Perícia da PCMG",
    page_icon="📍",
    layout="wide"
)


# ==========================================
# 2. CARREGAMENTO DOS DADOS
# ==========================================

@st.cache_data
def carregar_dados():

    cidades = gpd.read_file(
        "data/cidade_com_geometria2.json"
    )

    mg = gpd.read_file("data/MG.json")

    if cidades.crs is not None:
        cidades = cidades.to_crs(epsg=4326)

    if mg.crs is not None:
        mg = mg.to_crs(epsg=4326)

    return cidades, mg


cidades_df, contorno_MG = carregar_dados()


# ==========================================
# 3. SIDEBAR E FILTROS
# ==========================================

st.sidebar.title("Navegação")

lista_cidades = sorted(
    cidades_df["Cidade"].dropna().unique().tolist()
)

cidade_selecionada = st.sidebar.selectbox(
    "Selecione um município:",
    ["Todos"] + lista_cidades
)

st.sidebar.markdown("---")

st.sidebar.caption(
    "Projeto de visualização da distribuição "
    "territorial dos postos de perícia da PCMG."
)


# ==========================================
# 4. INDICADORES
# ==========================================

st.title("Postos de Perícia da PCMG")

st.markdown(
    "Distribuição territorial das unidades periciais "
    "em Minas Gerais."
)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Municípios analisados",
        cidades_df["Cidade"].nunique()
    )

with col2:
    st.metric(
        "Número de peritos",
        int(cidades_df["Num. de Peritos"].sum())
    )

with col3:
    st.metric(
        "População",
        f"{cidades_df['populacao'].sum():,.0f}".replace(",", ".")
    )


# ==========================================
# 5. CONSTRUÇÃO DO MAPA
# ==========================================

st.subheader("Distribuição geográfica")

m = folium.Map(
    location=[-18.5, -44.0],
    zoom_start=6,
    tiles="CartoDB positron",
    control_scale=True
)


# ------------------------------------------
# Contorno de Minas Gerais
# ------------------------------------------

folium.GeoJson(
    contorno_MG,
    name="Minas Gerais",
    style_function=lambda feature: {
        "color": "#617fd0",
        "weight": 2,
        "fillOpacity": 0
    }
).add_to(m)


# ------------------------------------------
# Contorno dos municípios
# ------------------------------------------

def estilo_municipio(feature):

    selecionado = (
        feature["properties"]["Cidade"] == cidade_selecionada
    )

    return {
        "color": "#c03cbe",
        "weight": 2 if selecionado else 0.8,
        "fillColor": (
            "#e5a1e3" if selecionado else "#c03cbe"
        ),
        "fillOpacity": (
            0.65 if selecionado else 0.15
        )
    }


folium.GeoJson(
    cidades_df,
    name="Municípios",
    style_function=estilo_municipio,

    tooltip=folium.GeoJsonTooltip(
        fields=["Cidade"],
        aliases=["Município:"]
    ),

    popup=folium.GeoJsonPopup(
        fields=[
            "Cidade",
            "Num. de Peritos",
            "populacao",
            "AREA_KM2"
        ],
        aliases=[
            "Município:",
            "Número de peritos:",
            "População:",
            "Área (km²):"
        ],
        localize=True
    )

).add_to(m)


# ------------------------------------------
# Enquadramento do mapa
# ------------------------------------------

if cidade_selecionada == "Todos":

    bounds = contorno_MG.total_bounds

else:

    bounds = cidades_df.loc[
        cidades_df["Cidade"] == cidade_selecionada
    ].total_bounds


m.fit_bounds([
    [bounds[1], bounds[0]],
    [bounds[3], bounds[2]]
])


# ------------------------------------------
# Plugins e controles
# ------------------------------------------

Fullscreen().add_to(m)

MiniMap(
    toggle_display=True
).add_to(m)

folium.LayerControl(
    collapsed=False
).add_to(m)


# ------------------------------------------
# Exibição
# ------------------------------------------

st_folium(
    m,
    width=None,
    height=650,
    key="mapa_pericia"
)


# ==========================================
# 6. TABELA DE DADOS
# ==========================================

st.subheader("Dados municipais")

tabela_apresentar = cidades_df[
    [
        "Cidade",
        "Num. de Peritos",
        "populacao",
        "AREA_KM2"
    ]
].copy()

tabela_apresentar.columns = [
    "Município",
    "N. de Peritos",
    "População",
    "Área (km²)"
]

# Filtro da tabela
if cidade_selecionada != "Todos":

    tabela_apresentar = tabela_apresentar[
        tabela_apresentar["Município"] == cidade_selecionada
    ]


st.dataframe(
    tabela_apresentar,
    use_container_width=True,
    hide_index=True
)


# ==========================================
# 7. SOBRE O PROJETO
# ==========================================

st.markdown("---")

st.markdown(
    """
    **Sobre o projeto**

    Visualização da distribuição territorial dos postos
    de perícia da Polícia Civil de Minas Gerais.

    [GitHub - Rodrigo Zonzin](https://github.com/RodrigoZonzin/postos_periciais_mg)
    """
)
