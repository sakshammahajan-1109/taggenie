"""
YouTube Data API helper functions.

Handles:
- Searching for top-performing videos related to a topic (competitor research)
- Pulling tags, titles, and view counts from those videos
- Aggregating the most common keywords creators in that niche are already
  ranking with, so TagGenie's AI generation step has real signal to work
  with instead of guessing in a vacuum.
"""

from collections import Counter
import re
from googleapiclient.discovery import build


STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "for", "on", "with",
    "how", "what", "why", "is", "are", "this", "that", "you", "your", "i",
    "it", "vs", "video", "new", "best", "top",
}


def get_client(api_key: str):
    """Build an authenticated YouTube Data API client."""
    return build("youtube", "v3", developerKey=api_key)


def search_top_videos(api_key: str, query: str, max_results: int = 15):
    """
    Search YouTube for videos related to `query`, ordered by relevance,
    and return their id/title/viewCount so we can study what's working.
    """
    youtube = get_client(api_key)

    search_resp = youtube.search().list(
        q=query,
        part="id",
        type="video",
        maxResults=max_results,
        order="relevance",
    ).execute()

    video_ids = [item["id"]["videoId"] for item in search_resp.get("items", [])]
    if not video_ids:
        return []

    videos_resp = youtube.videos().list(
        id=",".join(video_ids),
        part="snippet,statistics",
    ).execute()

    results = []
    for item in videos_resp.get("items", []):
        snippet = item.get("snippet", {})
        stats = item.get("statistics", {})
        results.append({
            "video_id": item["id"],
            "title": snippet.get("title", ""),
            "tags": snippet.get("tags", []),
            "description": snippet.get("description", ""),
            "channel": snippet.get("channelTitle", ""),
            "views": int(stats.get("viewCount", 0)),
        })

    results.sort(key=lambda v: v["views"], reverse=True)
    return results


def extract_keyword_signal(videos: list):
    """
    Given a list of competitor videos, aggregate:
    - most frequently reused tags
    - most frequent meaningful words in top-performing titles
    This becomes the "keyword signal" fed into the AI generator.
    """
    tag_counter = Counter()
    word_counter = Counter()

    for v in videos:
        for tag in v.get("tags", []):
            tag_counter[tag.lower().strip()] += 1

        title_words = re.findall(r"[a-zA-Z0-9']+", v.get("title", "").lower())
        for w in title_words:
            if w not in STOPWORDS and len(w) > 2:
                word_counter[w] += 1

    top_tags = [tag for tag, _ in tag_counter.most_common(20)]
    top_words = [w for w, _ in word_counter.most_common(20)]

    return {
        "top_tags": top_tags,
        "top_title_words": top_words,
        "sample_titles": [v["title"] for v in videos[:8]],
    }
