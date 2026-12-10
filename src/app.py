import streamlit as st
import pandas as pd
import os
import math
from sidebar import show_sidebar  # Import the sidebar function

# Page Configuration
st.set_page_config(page_title="AI Support Triage", layout="wide")

# ==========================================
# 1. Load Data (Shared Function)
# ==========================================
@st.cache_data
def load_data():
    try:
        # Path to the folder containing the CSV files (works locally & on cloud)
        base_path = os.path.dirname(os.path.abspath(__file__))
        
        # Read all 5 CSV files
        routing_df = pd.read_csv(os.path.join(base_path, 'routing_dashboard_data.csv'))
        priority_df = pd.read_csv(os.path.join(base_path, 'priority_results.csv'))
        sentiment_df = pd.read_csv(os.path.join(base_path, 'sentiment_results.csv'))
        type_df = pd.read_csv(os.path.join(base_path, 'type_results.csv'))
        sub_routing_df = pd.read_csv(os.path.join(base_path, 'sub_routing_results.csv'))

        # Merge using Left Join to keep all tickets
        merged_df = pd.merge(routing_df, priority_df[['Ticket_Index', 'Predicted_Priority']], on='Ticket_Index', how='left')
        merged_df = pd.merge(merged_df, sentiment_df[['Ticket_Index', 'Predicted_Sentiment']], on='Ticket_Index', how='left')
        merged_df = pd.merge(merged_df, type_df[['Ticket_Index', 'Predicted_Type']], on='Ticket_Index', how='left')
        merged_df = pd.merge(merged_df, sub_routing_df[['Ticket_Index', 'Predicted_Sub_Routing']], on='Ticket_Index', how='left')
        
        # Fill missing values
        merged_df['Predicted_Priority'] = merged_df['Predicted_Priority'].fillna('Unknown')
        merged_df['Predicted_Sentiment'] = merged_df['Predicted_Sentiment'].fillna('Unknown')
        merged_df['Predicted_Type'] = merged_df['Predicted_Type'].fillna('Unknown')
        merged_df['Predicted_Sub_Routing'] = merged_df['Predicted_Sub_Routing'].fillna('N/A') # 
        if 'event_type' in merged_df.columns:
            merged_df['event_type'] = merged_df['event_type'].fillna('Baseline (No Event)')
            
        # Apply Smart Logic
        THRESHOLD = 0.70
        def determine_status(row):
            if row['Confidence_Score'] < THRESHOLD:
                return 'Review Queue'
            
            if row['Predicted_Type'] in ['bug', 'outage', 'security']:
                return 'High-Risk Auto-Assigned'
            elif row['Predicted_Type'] == 'how_to':
                return 'Auto-Resolved'
            else:
                return 'Auto-Assigned'
        
        merged_df['Status'] = merged_df.apply(determine_status, axis=1)
        
        return merged_df
    except FileNotFoundError as e:
        st.error(f" File not found at: {e}")
        return None

# ==========================================
# 2. Home Page & Navigation
# ==========================================
def home_page():
    df = load_data()
    if df is not None:
        show_sidebar(df)

    st.title("🎫 AI-Powered Support Ticket")
    st.markdown("### Welcome to the AI Ticket Dashboard")

    if df is not None:
        st.info(" Use the sidebar to navigate to the Review Queue, High-Risk Tickets, or Analytics.")
        
        st.markdown("---")
        st.markdown("""
        **System Workflow:**
        1. **Incoming Ticket:** Text is processed.
        2. **AI Models:** Predict Routing, Priority, Sentiment, and Type.
        3. **Smart Logic:** 
           - Low confidence → **Human Review Queue**
           - High-risk types (Bug, Outage, Security) → **High-Risk Auto-Assigned**
           - Simple Inquiries → **Auto-Resolved**
        4. **Analytics:** View business insights and distributions.
        """)
    else:
        st.error("Please ensure all 5 CSV files are in the correct folder.")

pg = st.navigation([
    st.Page(home_page, title="Home", icon="🏠", default=True),
    st.Page("pages/1_Review_Queue.py", title="Review Queue", icon="🚨"),
    st.Page("pages/2_Analytics.py", title="Analytics", icon="📊"),
    st.Page("pages/3_High_Risk.py", title="High Risk", icon="🟠"),
    st.Page("pages/4_Reply_Suggestions.py", title="Smart Replies", icon="💬"),
])
pg.run()