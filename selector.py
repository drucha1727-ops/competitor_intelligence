def shortlist_competitors(apps, top_n=3):
    # sort by rating
    sorted_apps = sorted(apps, key=lambda x: x["score"], reverse=True)
    return sorted_apps[:top_n]