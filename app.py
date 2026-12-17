"""Interface web: streamlit run app.py"""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

RAIZ = Path(__file__).parent
sys.path.insert(0, str(RAIZ / "src"))
from triagem.modelo_ml import Triagem  # noqa: E402

st.set_page_config(page_title="Triagem de chamados", page_icon="🎫")
st.title("🎫 Triagem de chamados com IA")
st.caption("Classifica o chamado por categoria e prioridade e sugere uma primeira resposta.")


@st.cache_resource
def modelo_ml():
    return Triagem().treinar(pd.read_csv(RAIZ / "data" / "chamados.csv"))


texto = st.text_area("Mensagem do cliente", "boa noite, a impressora parou e estamos sem receber pedido, loja cheia")
usar_llm = st.toggle("Também classificar com o Claude (precisa de ANTHROPIC_API_KEY)")

if st.button("Classificar", type="primary") and texto.strip():
    col1, col2 = st.columns(2)
    ml = modelo_ml().prever(texto)
    with col1:
        st.subheader("Modelo de ML")
        st.metric("Categoria", ml["categoria"], f"confiança {ml['confianca_categoria']:.0%}", delta_color="off")
        st.metric("Prioridade", ml["prioridade"], f"confiança {ml['confianca_prioridade']:.0%}", delta_color="off")
    if usar_llm:
        from triagem.llm import classificar

        with col2, st.spinner("Consultando o Claude..."):
            r = classificar(texto)
            st.subheader("Claude")
            st.metric("Categoria", r["categoria"])
            st.metric("Prioridade", r["prioridade"])
        st.info(f"**Resumo:** {r['resumo']}")
        st.success(f"**Resposta sugerida:** {r['resposta_sugerida']}")
