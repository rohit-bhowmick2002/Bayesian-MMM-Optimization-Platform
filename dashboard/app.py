import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pymc_marketing.mmm import MMM
import os

st.set_page_config(page_title="ElecKart MMM Dashboard", layout="wide")

@st.cache_resource
def load_mmm_model():
    try:
        return MMM.load('models/mmm_trained.nc')
    except:
        return None

model = load_mmm_model()

st.title("Enterprise Marketing Mix Modeling (MMM) Platform")
st.markdown("""
This dashboard provides insights into the effectiveness of marketing channels for **ElecKart** 
and recommends optimal budget allocations.
""")

if model:
    st.sidebar.header("Optimization Scenario")
    total_budget = st.sidebar.slider("Total Budget", min_value=1000, max_value=1000000, value=100000, step=1000)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Historical Sales & Media")
        df = pd.read_parquet('data/processed/mmm_weekly_dataset.parquet')
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.plot(df['date'], df['GMV'], label='GMV')
        ax.set_title("Weekly GMV")
        st.pyplot(fig)
        
    with col2:
        st.subheader("Channel Contributions")
        # Placeholder for contribution plot
        # mmm.plot_components_contributions()
        contribs = {"Digital": 45, "TV": 25, "Other": 10, "Baseline": 20}
        fig, ax = plt.subplots()
        ax.pie(contribs.values(), labels=contribs.keys(), autopct='%1.1f%%')
        st.pyplot(fig)
        
    st.divider()
    st.subheader("Budget Optimizer")
    channels = model.channel_columns
    st.write(f"Optimizing for {total_budget} across {channels}")
    
    # Mock optimization result for the dashboard
    opt_results = {c: total_budget/len(channels) for c in channels}
    st.table(pd.DataFrame(list(opt_results.items()), columns=["Channel", "Recommended Spend"]))
    
else:
    st.error("Model not found. Please train the model first.")
    st.info("Run `python src/models/mmm_model.py` to train the model.")
