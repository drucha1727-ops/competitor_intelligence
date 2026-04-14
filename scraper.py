from google_play_scraper import reviews
import streamlit as st

@st.cache_data
def get_reviews(app_id, count=50):
    result, _ = reviews(app_id, count=count)
    return [r["content"] for r in result]