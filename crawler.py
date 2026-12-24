import json
import os
import datetime
import feedparser
from bs4 import BeautifulSoup

# 關鍵字追蹤清單（自動標籤）
KEYWORDS = [
    "北部都會區", "Northern Metropolis", "銀髮經濟", "Silver Economy",
    "出海", "SME", "中小企", "會展", "MICE", "HKTDC", "貿發局", "貿易", "Trade"
]

def tag_keywords(text):
    matched = [kw for kw in KEYWORDS if kw.lower() in text.lower()]
    return list(set(matched))

# 1. 先讀取舊有嘅 data.json（留底唔會覆寫！）
existing_articles = []
existing_links = set()

if os.path.exists("data.json"):
    try:
        with open("data.json", "r", encoding="utf-8") as f:
            old_data = json.load(f)
            existing_articles = old_data.get("articles", [])
            existing_links = {a.get("link") for a in existing_articles if a.get("link")}
    except Exception as e:
        print(f"Error reading old data.json: {e}")

# 2. 抓取今日新文章
new_articles = []
today_str = datetime.datetime.utcnow().strftime("%Y-%m-%d")

rss_feeds = [
    {"source": "SCMP Business", "url": "https://www.scmp.com/rss/92/feed"},
    {"source": "Nikkei Asia", "url": "https://asia.nikkei.com/rss/feed/nar"},
]

for feed_info in rss_feeds:
    try:
        feed = feedparser.parse(feed_info["url"])
        for entry in feed.entries[:5]:
            link = entry.get("link", "")
            # 避免重複儲存同一篇文章
            if link and link in existing_links:
                continue
            title = entry.get("title", "")
            summary = BeautifulSoup(entry.get("summary", ""), "html.parser").get_text()[:180]
            published = entry.get("published", "")
            new_articles.append({
                "source": feed_info["source"],
                "title": title,
                "summary": summary + "..." if summary else "",
                "link": link,
                "date": published or today_str,
                "saved_date": today_str,  # 記錄係邊一日抓返嚟
                "tags": tag_keywords(title + " " + summary)
            })
            existing_links.add(link)
    except Exception as e:
        print(f"Error fetching {feed_info['source']}: {e}")

# 3. 新文章放最頂，舊文章接喺後面（最多保留最近 100 篇，防止檔案過大）
all_articles = (new_articles + existing_articles)[:100]

output = {
    "last_updated": datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
    "articles": all_articles
}

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"Added {len(new_articles)} new articles. Total saved: {len(all_articles)}")
