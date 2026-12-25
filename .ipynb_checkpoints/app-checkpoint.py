import streamlit as st
import pandas as pd 

df_cidades = pd.read_csv('cidades2.csv', index_col = 0)
print(df_cidades) 

st.title("Postos de Perícia")


st.write(df_cidades)