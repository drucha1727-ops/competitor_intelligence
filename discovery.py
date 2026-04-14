from google_play_scraper import search, app
import streamlit as st

@st.cache_data
def find_similar_apps(app_name, limit=10):
    results = search(app_name, lang="en", country="in", n_hits=limit)

    apps = []

    for r in results:
        try:
            details = app(r["appId"], lang="en", country="in")

            apps.append({
                "name": r.get("title", "Unknown"),
                "app_id": r.get("appId"),
                "rating": details.get("score", 0),
                "reviews": details.get("reviews", 0),
                "installs": details.get("installs", "N/A"),
                "genre": details.get("genre", ""),
                "description": details.get("description", "")[:500]
            })

        except Exception as e:
            # ✅ SKIP broken apps instead of crashing
            continue

    return apps


@st.cache_data
def get_app_by_name(app_name):
    results = search(app_name, lang="en", country="in", n_hits=3)

    for r in results:
        try:
            details = app(r["appId"], lang="en", country="in")

            return {
                "name": r["title"],
                "app_id": r["appId"],
                "rating": details.get("score", 0),
                "reviews": details.get("reviews", 0),
                "installs": details.get("installs", "N/A"),
                "genre": details.get("genre", ""),
                "description": details.get("description", "")[:500]
            }

        except:
            continue  # try next result

    return None  # if all fail