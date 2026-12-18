import streamlit as st
import numpy as np
import pandas as pd

st.write("Oi")

# Mapa de MOC
map_data = pd.DataFrame(
    np.random.randn(200, 2) / [50, 50] + [-16.731765, -43.863938],   # latitude e longitude de MOC
    columns=['lat', 'lon'])

st.map(map_data)