import streamlit as st
import pandas as pd
import json
import os
from discovery import find_similar_apps, get_app_by_name
from analyzer import analyze_text
from scraper import get_reviews
from prompts import *
from news import get_competitor_news
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

st.set_page_config(layout="wide")
st.title("🚀 PM Competitor Intelligence Dashboard")

HISTORY_FILE = "history.json"

# ---------------- INIT ----------------
for key in ["our_app", "apps", "selected", "final"]:
    if key not in st.session_state:
        st.session_state[key] = None if key == "our_app" else []

# ---------------- INPUT ----------------
st.sidebar.header("Analyze Your App")
app_name = st.sidebar.text_input("Enter App Name")

if st.sidebar.button("Run Analysis"):

    app_data = get_app_by_name(app_name)

    if not app_data:
        st.error("App not found")
        st.stop()

    st.session_state.our_app = app_data
    st.session_state.apps = find_similar_apps(app_name)

# ---------------- BASELINE ----------------
if st.session_state.our_app:

    our = st.session_state.our_app

    st.subheader("📌 Your App (Baseline)")
    st.markdown(f"""
    **Name:** {our['name']}  
    **Rating:** {our['rating']}  
    **Installs:** {our['installs']}  
    **Category:** {our['genre']}
    """)

# ---------------- SELECT ----------------
if st.session_state.apps:

    st.subheader("Select Competitors (Max 6)")

    selected = []

    for i, app in enumerate(st.session_state.apps):
        if len(selected) < 6:
            if st.checkbox(app["name"], key=f"c_{i}"):
                selected.append(app)

    st.session_state.selected = selected

# ---------------- ANALYSIS ----------------
if st.button("Analyze Competitors"):

    if len(st.session_state.selected) == 0:
        st.error("Select at least one competitor")
    else:
        st.session_state.final = st.session_state.selected

# ---------------- MAIN ANALYSIS ----------------
if st.session_state.final:

    our = st.session_state.our_app

    data = []
    features_dict = {}
    competitor_summary = ""

    # -------- YOUR APP FEATURES --------
    our_features_raw = analyze_text(extract_features_prompt(our["description"]))
    our_features = [f.strip("- ") for f in our_features_raw.split("\n") if f.strip()]
    features_dict[our["name"]] = our_features

    # -------- YOUR APP IN TABLE --------
    data.append({
        "App": our["name"],
        "Rating": our["rating"],
        "Installs": our["installs"],
        "Category": our["genre"],
        "Type": "Your App"
    })

    st.subheader("📊 Competitor Details")

    # -------- COMPETITORS --------
    for idx, app in enumerate(st.session_state.final):

        with st.expander(app["name"]):

            st.markdown(f"""
            **Rating:** {app['rating']}  
            **Installs:** {app['installs']}  
            **Category:** {app['genre']}
            """)

            # Reviews → insights
            reviews = get_reviews(app["app_id"], 30)
            insights = analyze_text(
                review_analysis_prompt("\n".join(reviews[:10]))
            )
            st.write("Insights:")
            st.write(insights)

            # Features
            features_raw = analyze_text(extract_features_prompt(app["description"]))
            feature_list = [f.strip("- ") for f in features_raw.split("\n") if f.strip()]
            st.write("Features:")
            st.write(feature_list)

            features_dict[app["name"]] = feature_list

            # News
            news = get_competitor_news(app["name"])
            st.write("Business Signals:")
            if news:
                for n in news:
                    st.write(f"- {n['title']} ({n['source']})")
            else:
                st.write("No major updates")

        data.append({
            "App": app["name"],
            "Rating": app["rating"],
            "Installs": app["installs"],
            "Category": app["genre"],
            "Type": "Competitor"
        })

        competitor_summary += f"{app['name']} features: {feature_list}\n"

    # ---------------- COMPARISON TABLE ----------------
    st.subheader("📊 Market Comparison")
    df = pd.DataFrame(data)
    st.dataframe(df)

    # ---------------- FEATURE GAP MATRIX ----------------
    st.subheader("🧩 Feature Gap Matrix")

    all_features = set()
    for f_list in features_dict.values():
        all_features.update(f_list)

    matrix = []

    for feature in all_features:
        row = {"Feature": feature}

        for app_name in features_dict:
            row[app_name] = "✅" if feature in features_dict[app_name] else "❌"

        matrix.append(row)

    df_matrix = pd.DataFrame(matrix)
    st.dataframe(df_matrix)

    # ---------------- GAP ANALYSIS ----------------
    gap = analyze_text(
        gap_analysis_prompt(our, competitor_summary)
    )

    st.subheader("⚔️ What You Should Improve")
    st.write(gap)

    # ---------------- ACTION PLAN ----------------
    st.subheader("🎯 Action Plan")

    actions_raw = analyze_text(action_items_prompt(gap))

    try:
        actions_json = json.loads(actions_raw)
        df_actions = pd.DataFrame(actions_json)
        st.dataframe(df_actions)
    except:
        st.write(actions_raw)

    # ---------------- BUSINESS INSIGHTS ----------------
    st.subheader("📈 Business Insights")

    biz = analyze_text(f"""
    Our app: {our}
    Competitors: {data}

    Give:
    - Market position
    - Risks
    - Opportunities
    """)

    st.write(biz)

    # ---------------- PDF DOWNLOAD ----------------
    def create_pdf(text):
        doc = SimpleDocTemplate("report.pdf")
        styles = getSampleStyleSheet()
        content = []

        for line in text.split("\n"):
            content.append(Paragraph(line, styles["Normal"]))
            content.append(Spacer(1, 10))

        doc.build(content)

    if st.button("📄 Generate PDF"):
        create_pdf(gap + "\n\n" + actions_raw)

        with open("report.pdf", "rb") as f:
            st.download_button(
                "Download Report",
                f,
                file_name="competitor_analysis.pdf"
            )

    # ---------------- SAVE HISTORY ----------------
    if st.button("💾 Save Analysis"):

        record = {
            "app": our["name"],
            "data": data,
            "gap": gap
        }

        if os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, "r") as f:
                history = json.load(f)
        else:
            history = []

        history.append(record)

        with open(HISTORY_FILE, "w") as f:
            json.dump(history, f)

        st.success("Saved")

# ---------------- VIEW HISTORY ----------------
if st.sidebar.button("View History"):

    if os.path.exists(HISTORY_FILE):

        with open(HISTORY_FILE, "r") as f:
            history = json.load(f)

        for h in history[::-1]:
            with st.expander(h["app"]):
                st.write(h["data"])
                st.write(h["gap"])
    else:
        st.write("No history yet")