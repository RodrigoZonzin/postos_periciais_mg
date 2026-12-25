
import streamlit as st
import pandas as pd
import geopandas as gpd
import folium

from streamlit_folium import st_folium_static
from folium.plugins import Fullscreen, MiniMap


st.set_page_config(
    page_title="Postos de Perícia da PCMG",
    page_icon="🚔",
    layout="wide"
)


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

st.title("Postos periciais da PCMG")

st.markdown(
    """
    Distribuição territorial
    """
)


col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Quantidade de municípios (exceto o novo PPI de Extrema)",
        cidades_df["Cidade"].nunique()
    )

with col2:
    st.metric(
        "Total de peritos",
        int(cidades_df["Num. de Peritos"].sum())
    )

with col3:
    st.metric(
        "População total nas cidades com SRTCs/IC",
        f"{cidades_df['populacao'].sum():,.0f}".replace(",", ".")
    )

st.subheader("Distribuição geográfica")

m = folium.Map(
    location=[-18.5, -44.0],
    zoom_start=7,
    tiles='https://tile.openstreetmap.de/{z}/{x}/{y}.png', # Servidor alternativo
    attr='&copy; OpenStreetMap contributors',
    control_scale=True
)


folium.GeoJson(
    contorno_MG,
    name="Minas Gerais",
    style_function=lambda feature: {
        "color": "#617fd0",
        "weight": 2,
        "fillOpacity": 0
    }
).add_to(m)

def estilo_municipio(feature):

    return {
        "color": "#c03cbe",
        "weight": 0.8,
        "fillColor": "#e5a1e3",
        "fillOpacity": 0.15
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


bounds = contorno_MG.total_bounds

m.fit_bounds([
    [bounds[1], bounds[0]],
    [bounds[3], bounds[2]]
])


Fullscreen().add_to(m)

MiniMap(
    toggle_display=True
).add_to(m)

#folium.LayerControl(
#    collapsed=False
#).add_to(m)

st_folium_static(
    m,
    width=None,
    height=650,
    key="mapa_pericia"
)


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
tabela_apresentar['Distância até a Capital'] = [1 for _ in range(66)]

st.dataframe(
    tabela_apresentar,
    use_container_width=True,
    hide_index=True
)


st.markdown("---")

st.markdown(
    """
    Dados em
    [GitHub - Rodrigo Zonzin](https://github.com/RodrigoZonzin/postos_periciais_mg).
    """
)
