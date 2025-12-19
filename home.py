
import streamlit as st
import pandas as pd

df = pd.DataFrame({
    "name":["Alice","Bob","Charlie","David","Eva"],
    "age":[24,30,22,35,28] ])


st.title("Welcome to streamlit")
st.write("hello world")
st.header("This is a header")
st.markdown("This is a markdown")
st.caption("This is a caption")
st.subheader("This is a subheader") 
st.text("This is a text")
st.write(df)


name= st.text_input("Name")
st.header(f'The user name is {name}')


