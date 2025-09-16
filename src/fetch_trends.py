"""
Fetch trending job-related topics from Google Trends using pytrends,
filter for job-related keywords, dedupe, and append to Google Sheet.
"""
from pytrends.request import TrendReq
import pandas as pd
from datetime import datetime
from sheets_utils import sheet_to_df, df_to_sheet
import re

JOB_KEYWORDS = [
    "admit card", "admitcard", "result", "job notification", "recruitment",
    "exam notification", "vacancy", "job", "notification", "career", "hiring"
]

def is_job_related(title: str) -> bool:
    t = title.lower()
    return any(k in t for k in JOB_KEYWORDS)

def fetch_trending_searches(geo="IN"):
    pytrends = TrendReq(hl='en-US', tz=330)
    trending = pytrends.trending_searches(pn='india')  # default
    # trending is a pandas Series/DF
    return trending

def normalize_title(t: str) -> str:
    return re.sub(r"\s+", " ", t.strip())

def main():
    trending = fetch_trending_searches()
    # trending may be a DF with 0 index col; coerce to list
    titles = trending[0].tolist() if hasattr(trending, 0) else list(trending)
    rows = []
    for t in titles:
        title = normalize_title(t)
        if is_job_related(title):
            rows.append({
                "title": title,
                "source": "GoogleTrends",
                "collected_at": datetime.utcnow().isoformat(),
                "category": "",   # to be filled by GPT-1
                "processed": "no",
                "not_relevant": "no",
                "instagram_post": "",
                "blog_link": "",
                "youtube_reel": "",
                "youtube_thumbnail": ""
            })

    # merge with existing sheet and dedupe by title
    try:
        df_existing = sheet_to_df()
    except Exception:
        df_existing = pd.DataFrame(columns=["title","source","collected_at","category","processed","not_relevant","instagram_post","blog_link","youtube_reel","youtube_thumbnail"])

    df_new = pd.DataFrame(rows)
    if df_new.empty:
        print("No job-related trending items found.")
        return

    df_combined = pd.concat([df_existing, df_new], ignore_index=True)
    df_combined.drop_duplicates(subset=["title"], inplace=True)
    df_combined.reset_index(drop=True, inplace=True)

    df_to_sheet(df_combined)
    print(f"Appended {len(df_new)} rows; sheet now has {len(df_combined)} rows.")

if __name__ == "__main__":
    main()
