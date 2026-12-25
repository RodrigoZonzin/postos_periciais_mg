import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px


# Configuração da página
st.set_page_config(
    page_title="Dashboard Interativo - UFSJ",
    page_icon="📊",
    layout="wide"
)

# Título e Introdução
st.title("📊 Painel de Análise de Dados com Streamlit")
st.markdown("""
Esta aplicação web foi desenvolvida como material da disciplina de **Ferramentas para Data Science** da professora Carolina Xavier(DCOMP/UFSJ).
Explore os seletores na barra lateral para filtrar os dados e interagir com os gráficos.
""")

# Barra Lateral (Sidebar) - Controles e Filtros
st.sidebar.header("⚙️ Configurações e Filtros")
nome_usuario = st.sidebar.text_input("Seu Nome:", "Estudante DCOMP")
st.sidebar.write(f"Bem-vindo(a), **{nome_usuario}**!")

# Geração de Dados Simulados (Cache para otimização)
@st.cache_data
def carregar_dados():
    np.random.seed(42)
    datas = pd.date_range(start="2026-01-01", periods=100)
    campi = ["Santo Antônio", "Dom Bosco", "CTAN", "CAP"]
    
    df = pd.DataFrame({
        "Data": np.random.choice(datas, size=300),
        "Campus": np.random.choice(campi, size=300),
        "Acessos_Biblioteca": np.random.randint(10, 250, size=300),
        "Consumo_Restaurante": np.random.randint(50, 600, size=300),
        "Nota_Satisfacao": np.random.uniform(1.0, 5.0, size=300).round(1)
    })
    return df

df = carregar_dados()

# Filtro de Campus na Sidebar
campus_selecionado = st.sidebar.multiselect(
    "Selecione o(s) Campus:",
    options=df["Campus"].unique(),
    default=df["Campus"].unique()
)

# Filtragem do DataFrame
df_filtrado = df[df["Campus"].isin(campus_selecionado)]

# Layout em Colunas para KPIs / Métricas
col1, col2, col3 = st.columns(3)
col1.metric("Total de Registros", len(df_filtrado))
col2.metric("Média de Acessos à Biblioteca", f"{df_filtrado['Acessos_Biblioteca'].mean():.1f}")
col3.metric("Média de Satisfação", f"{df_filtrado['Nota_Satisfacao'].mean():.2f} / 5.0")

st.divider()

# Aba de Gráficos e Tabelas
tab1, tab2, tab3 = st.tabs(["📈 Gráficos Interativos (Plotly)", "📋 Tabela de Dados", "⚙️ Mecanismo de State"])

with tab1:
    st.subheader("Distribuição do Consumo no Restaurante Universitário por Campus")
    fig = px.box(
        df_filtrado, 
        x="Campus", 
        y="Consumo_Restaurante", 
        color="Campus",
        points="all",
        title="Consumo Diário por Campus"
    )
    st.plotly_chart(fig, width='stretch')

with tab2:
    st.subheader("Dados Filtrados")
    st.dataframe(df_filtrado, width='stretch')
    
    # Botão para Download dos Dados
    csv = df_filtrado.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Baixar Dados em CSV",
        data=csv,
        file_name="dados_ufsj_filtrados.csv",
        mime="text/csv"
    )

with tab3:
    st.subheader("Entendendo o st.session_state")
    st.write("No Streamlit, o código roda de cima para baixo a cada interação. O `session_state` preserva variáveis entre execuções.")
    
    if "contador" not in st.session_state:
        st.session_state.contador = 0

    if st.button("Incrementar Contador"):
        st.session_state.contador += 1

    st.write(f"Valor atual do contador: **{st.session_state.contador}**")
