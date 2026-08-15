"""
TagGenie — AI SEO Copilot for YouTube Creators
Streamlit app: paste a topic (or an existing video), get back optimized
titles, tags, and a description — grounded in real competitor keyword data.
"""

import os
import streamlit as st
from dotenv import load_dotenv

from utils.youtube_api import search_top_videos, extract_keyword_signal
from utils.transcript import get_transcript_text
from utils.ai_generator import generate_seo_package

load_dotenv()

st.set_page_config(page_title="TagGenie · YouTube SEO Copilot", page_icon="🧞", layout="wide")

# ---------- Sidebar: API keys ----------
st.sidebar.title("🔑 API Keys")
st.sidebar.caption("Keys are used only for this session and never stored.")
yt_key = st.sidebar.text_input("YouTube Data API Key", value=os.getenv("YOUTUBE_API_KEY", ""), type="password")
groq_key = st.sidebar.text_input("Groq API Key", value=os.getenv("GROQ_API_KEY", ""), type="password")
st.sidebar.caption("Free key: console.groq.com/keys — no credit card needed.")

st.sidebar.markdown("---")
st.sidebar.markdown(
    "**How it works**\n"
    "1. TagGenie searches YouTube for top-performing videos on your topic\n"
    "2. It extracts the tags & title patterns that are already working\n"
    "3. Groq's Llama 3.3 turns that signal + your topic into ready-to-paste metadata"
)

# ---------- Main ----------
st.title("🧞 TagGenie")
st.subheader("Stop guessing tags. Let data + AI write your YouTube metadata.")

mode = st.radio(
    "What are you optimizing?",
    ["A new video idea (topic only)", "An existing uploaded video (paste URL for transcript)"],
    horizontal=True,
)

topic = st.text_input("Video topic or working title", placeholder="e.g. How I edit videos 10x faster with AI")

video_url = ""
if mode.startswith("An existing"):
    video_url = st.text_input("YouTube video URL or ID", placeholder="https://youtube.com/watch?v=...")

col1, col2 = st.columns([1, 1])
with col1:
    do_research = st.checkbox("Pull competitor keyword research from YouTube", value=True)
with col2:
    num_competitors = st.slider("Competitor videos to analyze", 5, 20, 12)

generate_clicked = st.button("✨ Generate SEO Package", type="primary", use_container_width=True)

if generate_clicked:
    if not topic:
        st.error("Enter a video topic or working title first.")
        st.stop()
    if not groq_key:
        st.error("Add your Groq API key in the sidebar.")
        st.stop()

    keyword_signal = {}
    if do_research:
        if not yt_key:
            st.warning("No YouTube API key provided — skipping competitor research and generating from topic alone.")
        else:
            with st.spinner("Researching top-performing videos on this topic..."):
                try:
                    videos = search_top_videos(yt_key, topic, max_results=num_competitors)
                    keyword_signal = extract_keyword_signal(videos)
                    if videos:
                        st.success(f"Analyzed {len(videos)} competitor videos.")
                        with st.expander("See competitor research data"):
                            st.write("**Top reused tags:**", ", ".join(keyword_signal["top_tags"][:15]) or "None found")
                            st.write("**Common words in top titles:**", ", ".join(keyword_signal["top_title_words"][:15]))
                            st.write("**Sample top titles:**")
                            for t in keyword_signal["sample_titles"]:
                                st.write(f"- {t}")
                except Exception as e:
                    st.warning(f"Couldn't fetch competitor data ({e}). Generating from topic alone.")

    transcript_text = ""
    if video_url:
        with st.spinner("Fetching video transcript..."):
            try:
                transcript_text = get_transcript_text(video_url)
                st.success("Transcript pulled successfully.")
            except Exception as e:
                st.warning(f"Couldn't fetch transcript ({e}). Generating from topic alone.")

    with st.spinner("Generating your SEO package with Groq..."):
        try:
            result = generate_seo_package(
                api_key=groq_key,
                topic=topic,
                transcript=transcript_text,
                keyword_signal=keyword_signal,
            )
        except Exception as e:
            st.error(f"Generation failed: {e}")
            st.stop()

    st.markdown("---")
    st.header("Your SEO Package")

    st.subheader("📌 Title Options")
    for i, title in enumerate(result.get("titles", []), 1):
        st.code(title, language=None)

    st.subheader("🏷️ Tags")
    tags = result.get("tags", [])
    st.code(", ".join(tags), language=None)

    st.subheader("📝 Description")
    st.text_area("Copy-paste ready", value=result.get("description", ""), height=180)

    if result.get("reasoning"):
        st.caption(f"💡 Strategy: {result['reasoning']}")

    st.markdown("---")
    st.caption("Built for the Creator Automation Hackathon · TagGenie")
