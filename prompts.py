def ranking_prompt(app_name, apps):
    return f"""
    Pick top 6 closest competitors for: {app_name}

    Apps:
    {apps}

    Return ONLY names.
    """


def review_analysis_prompt(reviews):
    return f"""
    Analyze reviews:

    {reviews}

    Return:
    - Likes
    - Pain Points
    - Feature Gaps
    """


# ✅ ADD THIS (MISSING FUNCTION)
def extract_features_prompt(description):
    return f"""
    You are a product expert.

    Extract core product features from this app description.

    Description:
    {description}

    Output:
    - Bullet list of features
    - Keep it concise
    """


def gap_analysis_prompt(our_app, competitor_data):
    return f"""
    You are a senior product manager.

    OUR APP:
    {our_app}

    COMPETITORS:
    {competitor_data}

    Analyze and give:

    1. Missing features (critical gaps)
    2. Weak areas vs competitors
    3. What competitors do better
    4. Opportunities to win users
    5. Business-driven insights (based on trends/news)
    """


def action_items_prompt(insights):
    return f"""
    Based on insights:

    {insights}

    Generate:

    - Action
    - Priority (High/Medium/Low)
    - Impact (High/Medium/Low)
    - Team (Product/Design/Engineering/Marketing)

    Format cleanly.
    """