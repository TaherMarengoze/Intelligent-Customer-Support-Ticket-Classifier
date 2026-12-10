import math

import streamlit as st

from app import load_data            # نفس طريقة باقي الصفحات (بيستخدم نفس مسار الـ CSV بتاعهم)
from sidebar import show_sidebar

st.title("💡 Reply Suggestions")
st.markdown("*Suggested replies taken from the most similar past support tickets. "
            "Always review and fill in the placeholders (e.g. [account number]) before sending.*")


# ==========================================
# Suggester: بيتحمّل عند أول ضغطة بس (مش وقت فتح الصفحة)
# ==========================================
@st.cache_resource(show_spinner=False)
def _load_suggester():
    from suggester import TicketSuggester     # هنا عشان PyTorch مايتحمّلش وقت فتح الصفحة
    return TicketSuggester()                  # لو فشل، Streamlit مبيحفظش الفشل


def load_suggester():
    try:
        return _load_suggester(), None
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"


@st.cache_data(show_spinner=False)
def get_suggestions(_suggester, ticket_text):
    return _suggester.suggest(ticket_text, k=3)


def render_suggestions(ticket_text):
    with st.spinner("Searching similar tickets... (the first time it also loads the model)"):
        suggester, err = load_suggester()
        suggestions = get_suggestions(suggester, ticket_text) if suggester else []
    if err:
        st.warning(f"Reply suggestions unavailable: {err}")
    elif not suggestions:
        st.caption("No similar past ticket found. Please handle this one manually.")
    for n, s in enumerate(suggestions, 1):
        with st.expander(f"Suggestion {n} · similarity {s['score']:.2f}", expanded=(n == 1)):
            st.code(s['answer'], language=None)      # st.code فيه زرار نسخ
            st.caption(f"Based on a similar past ticket ({s['queue']}): {s['similar_ticket'][:150]}...")


@st.fragment    # الضغط على الزرار بيعيد رسم الجزء ده بس، مش الصفحة كلها
def suggestion_block(key, ticket_text):
    show_key = f"rs_show_{key}"
    if st.button("💡 Suggest replies", key=f"rs_btn_{key}"):
        st.session_state[show_key] = True
    if st.session_state.get(show_key):
        render_suggestions(ticket_text)


# ==========================================
# 1) اكتبي أو الصقي نص تذكرة
# ==========================================
st.subheader("1) Paste a ticket")
with st.form("rs_free_form"):
    free_text = st.text_area("Ticket text", height=120, placeholder="Describe the customer's problem...")
    submitted = st.form_submit_button("Find suggested replies")
if submitted and free_text.strip():
    st.session_state["rs_free_query"] = free_text.strip()
if st.session_state.get("rs_free_query"):
    render_suggestions(st.session_state["rs_free_query"])

# ==========================================
# 2) تذاكر الداشبورد
# ==========================================
st.markdown("---")
st.subheader("2) Tickets from the dashboard")

df = load_data()
if df is None:
    st.info("Dashboard data could not be loaded, but you can still use the box above.")
else:
    show_sidebar(df)

    statuses = list(df['Status'].dropna().unique())
    statuses.sort(key=lambda s: (s != 'Review Queue', s))        # Review Queue الأول
    status = st.selectbox("Show tickets with status:", statuses, key="rs_status")

    priority_order = {'critical': 1, 'high': 2, 'medium': 3, 'low': 4, 'Unknown': 5}
    sentiment_order = {'angry': 1, 'frustrated': 2, 'anxious': 3, 'confused': 4, 'neutral': 5, 'overwhelmed': 6, 'Unknown': 7}
    sub = df[df['Status'] == status].copy()
    sub['Priority_Rank'] = sub['Predicted_Priority'].map(priority_order).fillna(6)
    sub['Sentiment_Rank'] = sub['Predicted_Sentiment'].map(sentiment_order).fillna(8)
    sub = sub.sort_values(by=['Priority_Rank', 'Sentiment_Rank'])

    if len(sub) == 0:
        st.success(f"No tickets with status '{status}'.")
    else:
        c1, c2 = st.columns(2)
        per_page = int(c1.number_input("Tickets per page", min_value=5, max_value=200, value=20, step=5, key="rs_per_page"))
        total_pages = max(1, math.ceil(len(sub) / per_page))
        page = int(c2.number_input(f"Page (1 - {total_pages})", min_value=1, max_value=total_pages, value=1, step=1, key="rs_page"))
        start, end = (page - 1) * per_page, min(page * per_page, len(sub))
        st.caption(f"Showing tickets {start + 1}-{end} of {len(sub)}")

        for index, row in sub.iloc[start:end].iterrows():
            with st.container(border=True):
                header = (f"Priority: {str(row['Predicted_Priority']).upper()} | Routing: {row['Predicted_Routing']} | "
                          f"Sentiment: {str(row['Predicted_Sentiment']).upper()} | Type: {str(row['Predicted_Type']).upper()}")
                if row['Predicted_Priority'] == 'critical':
                    st.error(header)
                elif row['Predicted_Priority'] == 'high':
                    st.warning(header)
                else:
                    st.info(header)
                st.write(f"**Ticket Text:** {row['Ticket_Text']}")
                suggestion_block(index, str(row['Ticket_Text']))
