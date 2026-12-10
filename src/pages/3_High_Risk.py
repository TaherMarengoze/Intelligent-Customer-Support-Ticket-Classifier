import streamlit as st
import pandas as pd
import os
from app import load_data 
from sidebar import show_sidebar 

st.title("🟠 High-Risk Auto-Assigned Tickets")
st.markdown("*High confidence predictions for critical bugs or security issues. Auto-assigned, but flagged for manager awareness.*")

df = load_data()

if df is not None:
    show_sidebar(df)

    # Sorting
    priority_order = {'critical': 1, 'high': 2, 'medium': 3, 'low': 4, 'Unknown': 5}
    sentiment_order = {'angry': 1, 'frustrated': 2, 'anxious': 3, 'confused': 4, 'neutral': 5, 'overwhelmed': 6, 'Unknown': 7}
    
    df['Priority_Rank'] = df['Predicted_Priority'].map(priority_order).fillna(6)
    df['Sentiment_Rank'] = df['Predicted_Sentiment'].map(sentiment_order).fillna(8)
    
    high_risk_df = df[df['Status'] == 'High-Risk Auto-Assigned'].sort_values(by=['Priority_Rank', 'Sentiment_Rank'])

    if len(high_risk_df) > 0:
        for index, row in high_risk_df.iterrows(): 
            with st.container(border=True):
                # ✅ التعديل هنا: ضفنا الـ Sub-Routing
                st.warning(f"**{row['Predicted_Priority'].upper()}** | Routing: {row['Predicted_Routing']} (Sub: {row['Predicted_Sub_Routing']}) | Type: {row['Predicted_Type'].upper()} | Sentiment: {row['Predicted_Sentiment'].upper()}")
                st.write(f"**Ticket Text:** {row['Ticket_Text']}")
    else:
        st.success("No high-risk tickets found.")