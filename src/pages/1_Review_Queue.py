import streamlit as st
import pandas as pd
import os
import datetime # ✅ نقلنا الاستدعاء هنا فوق
from app import load_data 
from sidebar import show_sidebar 

st.title("🚨 Human Review Queue")
st.markdown("*Low confidence tickets that require a human to confirm the routing.*")

df = load_data()

if df is not None:

    show_sidebar(df)

    # Sorting Logic
    priority_order = {'critical': 1, 'high': 2, 'medium': 3, 'low': 4, 'Unknown': 5}
    sentiment_order = {'angry': 1, 'frustrated': 2, 'anxious': 3, 'confused': 4, 'neutral': 5, 'overwhelmed': 6, 'Unknown': 7}
    
    df['Priority_Rank'] = df['Predicted_Priority'].map(priority_order).fillna(6)
    df['Sentiment_Rank'] = df['Predicted_Sentiment'].map(sentiment_order).fillna(8)
    
    review_df = df[df['Status'] == 'Review Queue'].sort_values(by=['Priority_Rank', 'Sentiment_Rank'])

    if len(review_df) > 0:
        for index, row in review_df.iterrows(): 
            with st.container(border=True):
                # ==========================================
                # 1. Display Main Info (Priority | Routing | Sentiment | Type)
                # ==========================================
                if row['Predicted_Priority'] == 'critical':
                    st.error(f"**CRITICAL** | Routing: {row['Predicted_Routing']} | Sentiment: {row['Predicted_Sentiment'].upper()} | Type: {row['Predicted_Type'].upper()}")
                elif row['Predicted_Priority'] == 'high':
                    st.warning(f"**HIGH** | Routing: {row['Predicted_Routing']} | Sentiment: {row['Predicted_Sentiment'].upper()} | Type: {row['Predicted_Type'].upper()}")
                else:
                    st.info(f"Priority: {row['Predicted_Priority'].upper()} | Routing: {row['Predicted_Routing']} | Sentiment: {row['Predicted_Sentiment'].upper()} | Type: {row['Predicted_Type'].upper()}")
                
                # ==========================================
                # 2. Display Sub-Team Badge
                # ==========================================
                if row['Predicted_Sub_Routing'] != 'N/A':
                    st.markdown(
                        f"""
                        <div style="background-color: #e3f2fd; padding: 5px 10px; border-radius: 5px; display: inline-block; margin-bottom: 10px;">
                            <strong>🔧 Sub-Team:</strong> {row['Predicted_Sub_Routing']}
                        </div>
                        """, 
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        """
                        <div style="background-color: #f5f5f5; padding: 5px 10px; border-radius: 5px; display: inline-block; margin-bottom: 10px;">
                            <strong>🔧 Sub-Team:</strong> N/A
                        </div>
                        """, 
                        unsafe_allow_html=True
                    )

                # ==========================================
                # 3. Display Ticket Text
                # ==========================================
                st.write(f"**Ticket Text:** {row['Ticket_Text']}")
                
                # ==========================================
                # 4. Human Review Controls (Routing + Dynamic Sub-Routing + Confirm)
                # ==========================================
                col1, col2, col3 = st.columns([2, 2, 1])
                
                with col1:
                    # Define the main routing options
                    route_options = ['engineering', 'kb_autoresolve', 'sales_success', 'retention', 'security_incident']
                    
                    # Set the default index based on the model's prediction
                    default_route_index = route_options.index(row['Predicted_Routing']) if row['Predicted_Routing'] in route_options else 0
                    
                    correct_route = st.selectbox(
                        "Confirm/Change Routing:", 
                        route_options, 
                        index=default_route_index,
                        key=f"sel_route_{index}"
                    )
                
                with col2:
                    # Dynamic Sub-Team options based on the selected Routing
                    if correct_route == 'engineering':
                        sub_options = ['N/A', 'connectors', 'dashboards', 'reports', 'alerts']
                    elif correct_route == 'sales_success':
                        sub_options = ['N/A', 'billing', 'pricing', 'upgrade_request']
                    elif correct_route == 'retention':
                        sub_options = ['N/A', 'churn_risk', 'discount_request', 'cancellation']
                    elif correct_route == 'kb_autoresolve':
                        sub_options = ['N/A', 'how_to', 'documentation', 'faq']
                    else:
                        sub_options = ['N/A'] # Security incident or others
                    
                    # Check if the model's prediction exists in the new options
                    default_sub = row['Predicted_Sub_Routing'] if row['Predicted_Sub_Routing'] in sub_options else 'N/A'
                    
                    correct_sub = st.selectbox(
                        "Confirm/Change Sub-Team (Topic):", 
                        sub_options, 
                        index=sub_options.index(default_sub),
                        key=f"sel_sub_{index}"
                    )
                
                with col3:
                    st.markdown("<br>", unsafe_allow_html=True) 
                    if st.button("Confirm", key=f"btn_{index}", use_container_width=True):
                        # 1. Save to Audit Log
                        audit_entry = pd.DataFrame([{
                            'Ticket_Index': row['Ticket_Index'],
                            'Original_Routing': row['Predicted_Routing'],
                            'Final_Routing': correct_route,
                            'Original_Sub_Routing': row['Predicted_Sub_Routing'],
                            'Final_Sub_Routing': correct_sub,
                            'Reviewer': 'Human_Agent_1',
                            'Timestamp': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        }])
                        
                        audit_file = 'audit_log.csv'
                        # Create file if it doesn't exist, otherwise append
                        if not os.path.isfile(audit_file):
                            audit_entry.to_csv(audit_file, index=False)
                        else:
                            audit_entry.to_csv(audit_file, mode='a', header=False, index=False)
                        
                        # 2. Save to Feedback Loop if changed
                        if correct_route != row['Predicted_Routing'] or correct_sub != row['Predicted_Sub_Routing']:
                            feedback_entry = pd.DataFrame([{
                                'Ticket_Index': row['Ticket_Index'],
                                'Ticket_Text': row['Ticket_Text'],
                                'Original_Routing': row['Predicted_Routing'],
                                'Corrected_Routing': correct_route,
                                'Original_Sub': row['Predicted_Sub_Routing'],
                                'Corrected_Sub': correct_sub
                            }])
                            feedback_file = 'feedback_loop.csv'
                            if not os.path.isfile(feedback_file):
                                feedback_entry.to_csv(feedback_file, index=False)
                            else:
                                feedback_entry.to_csv(feedback_file, mode='a', header=False, index=False)

                        st.success(f"Ticket #{index} routed to **{correct_route}** (Sub: **{correct_sub}**)! Logged to Audit Log & Feedback Loop.")
    else:
        st.success("No tickets in the Review Queue currently.")