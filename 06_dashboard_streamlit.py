
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Inteligent Vision Retail", layout="wide")
st.title("Inteligent Vision Retail")
st.caption("Dashboard simples de contagem, ruptura e pedidos sugeridos")

csvs = sorted(Path("resultados").glob("resultado_*.csv"), key=lambda p: p.stat().st_mtime, reverse=True)

if not csvs:
    st.warning("Nenhum resultado encontrado. Primeiro rode o detector em uma foto de teste.")
    st.code("python 05_detectar_prateleira.py --imagem fotos_teste\\teste_001.jpg")
    st.stop()

arquivo = st.selectbox("Selecione um resultado", csvs, format_func=lambda p: p.name)
df = pd.read_csv(arquivo, sep=";")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Produtos monitorados", len(df))
col2.metric("Quantidade total", int(df["quantidade"].sum()))
col3.metric("Alertas", int((df["status"] != "OK").sum()))
col4.metric("Pedidos sugeridos", int((df["pedido_sugerido"] > 0).sum()))

st.subheader("Resumo")
st.dataframe(df, use_container_width=True)

st.subheader("Produtos abaixo do mínimo")
criticos = df[df["status"] != "OK"]
if criticos.empty:
    st.success("Nenhum produto abaixo do mínimo.")
else:
    st.dataframe(criticos, use_container_width=True)

img_path = Path("resultados") / arquivo.name.replace("resultado_", "resultado_").replace(".csv", ".jpg")
if img_path.exists():
    st.subheader("Imagem analisada")
    st.image(str(img_path), use_container_width=True)
