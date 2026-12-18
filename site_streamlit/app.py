import streamlit as st
import time
from extrai import tabela_pdf
from extrai import preenche_ocorrencia
from io import BytesIO

st.title('Preenche Ocorrência')

# Páginas:
st.page_link("app.py", label="Home", icon="🏠")
st.page_link("pages/page_1.py", label="Montes Claros", icon="1️⃣")
st.page_link("http://www.google.com", label="Google", icon="🌎")


# Add a selectbox to the sidebar:
add_selectbox = st.sidebar.selectbox(
    'How would you like to be contacted?',
    ('Email', 'Home phone', 'Mobile phone')
)

# Botão upload relatório de ponto:
folha_ponto = st.file_uploader("Faça upload do seu Espelho de Ponto abaixo:",type=".pdf",)

if folha_ponto is not None:
    tab = tabela_pdf(folha_ponto)
    #st.table(tab)

# Botão preencher ocorrência
ocorrencia = st.button('Preencher ocorrência')


# Se o botão preencher ocorrência for clicado:
if ocorrencia:

    # Add a placeholder
    latest_iteration = st.empty()
    bar = st.progress(0)
    
    progress_texto = 'Preenchendo arquivo...'
    for i in range(100):
        # Update the progress bar with each iteration.
        latest_iteration.text(f'Iteration {i+1}')
        bar.progress(i + 1,text=progress_texto)
        time.sleep(0.01)
    time.sleep(1)
    bar.empty()
    latest_iteration.empty()
    

    # Botão para baixar o arquivo preenchido | data = chama a função que retorna o arquivo
    st.download_button(
        label="Baixar arquivo",
        data=preenche_ocorrencia(tab), 
        file_name="ocorrencia_preenchida.docx",
        on_click="ignore",
        type="primary",
        icon=":material/download:",
    )

    # Programar o botão pra baixar o arquivo, tem um método p isso
    # If you want to prevent your app from rerunning when a user clicks the download button, wrap the download button in a fragment.