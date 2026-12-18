import streamlit as st
import time


for seconds in range(10):
    st.write(f"⏳ {seconds} seconds have passed")
    time.sleep(1)
st.write(":material/check: 10 seconds over!")
st.button("Rerun")