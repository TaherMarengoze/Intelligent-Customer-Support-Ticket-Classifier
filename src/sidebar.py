import streamlit as st
import pandas as pd

def show_sidebar(df):
    if df is not None:
        st.sidebar.header("System Overview")
        total = len(df)
        
        # Count each status
        review_count = len(df[df['Status'] == 'Review Queue'])
        high_risk_count = len(df[df['Status'] == 'High-Risk Auto-Assigned'])
        auto_resolved_count = len(df[df['Status'] == 'Auto-Resolved'])
        auto_assigned_count = len(df[df['Status'] == 'Auto-Assigned'])
        
        # Display Metrics
        st.sidebar.metric("Total Tickets", total)
        st.sidebar.metric("🔴 Review Queue (Human)", review_count)
        st.sidebar.metric("🟠 High-Risk Auto-Assigned", high_risk_count)
        st.sidebar.metric("🟢 Auto-Resolved (How-to)", auto_resolved_count)
        st.sidebar.metric("🔵 Auto-Assigned (Normal)", auto_assigned_count)