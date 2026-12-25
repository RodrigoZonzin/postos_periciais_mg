import streamlit as st
import pandas as pd 
import geopandas as gpd
import folium 
import numpy as np
from streamlit_folium import st_folium



cidades_df  = gpd.read_file('data/cidade_com_geometria2.json')
contorno_MG = gpd.read_file('data/MG.json')

tabela_apresentar = pd.DataFrame(cidades_df[['STRC', 'Num. de Peritos', 'populacao']]) 
tabela_apresentar.columns = ['Cidade', 'N. de Peritos', 'População']
tabela_apresentar['Distância até a capital'] = np.ones(66)

m = folium.Map(
    location=[-19.9227, -43.9451],
    zoom_start=11,
    #tiles='https://tile.openstreetmap.de/{z}/{x}/{y}.png', # Servidor alternativo
    #tiles="CartoDB positron",
    tiles="CartoDB Voyager",
    attr='&copy; OpenStreetMap contributors'
)

## Add o contorno de MG ao mapa 
folium.GeoJson(
    contorno_MG,
    name="Minas Gerais",
    style_function=lambda feature: {
        "color": "#617fd0cc",
        "weight": 2,
        "fillOpacity": 0.01
    }
).add_to(m)

cidades_mapa = cidades_df[
    ["Cidade", "populacao", "AREA_KM2", "Num. de Peritos", "geometry"]
].copy()

folium.GeoJson(
    cidades_mapa,
    name="Contorno das cidades",
    style_function=lambda feature: {
        "color": "#c03cbe95",
        "weight": 2,
        "fillOpacity": 0.5
    },
    tooltip=folium.GeoJsonTooltip(
        fields=["Cidade"],
        aliases=["Cidade:"]
    ),
    popup=folium.GeoJsonPopup(
        fields=["Cidade", "Num. de Peritos", "populacao", "AREA_KM2"],
        aliases=["Cidade:", "Num. de Peritos", "População:", "Área (km2):"],
        localize=True
    )
).add_to(m)


st.title("Postos de Perícia da PCMG")
st.header("Mapa com as STRCs no interior e IC")
st_data = st_folium(m, width=700, height=400)
st.header("Dados em tabela")
st.write(tabela_apresentar)
st.markdown("Dados etc em [GitHub - Rodrigo Zonzin](https://github.com/RodrigoZonzin/postos_periciais_mg)")