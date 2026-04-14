import requests

def get_competitor_news(query):
    url = f"https://newsapi.org/v2/everything?q={query}&pageSize=5&sortBy=publishedAt&apiKey=demo"

    try:
        res = requests.get(url).json()
        articles = res.get("articles", [])

        news = []
        for a in articles[:5]:
            news.append({
                "title": a["title"],
                "source": a["source"]["name"]
            })

        return news
    except:
        return []