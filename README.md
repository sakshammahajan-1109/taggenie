# 🧞 TagGenie — AI SEO Copilot for YouTube Creators

**Built for the Creator Automation Hackathon.**

TagGenie automates one of the most repetitive parts of publishing a video:
writing a title, tags, and description that actually get found. Instead of
guessing, it studies what's *already* ranking for your topic on YouTube,
then has an LLM turn that real keyword signal into ready-to-paste metadata.

## What it does

1. **Research** — searches YouTube for the top-performing videos on your
   topic and pulls their tags + title patterns (via the YouTube Data API).
2. **Ground** — aggregates that into a keyword signal: the tags creators in
   your niche are reusing, and the words that show up again and again in
   titles that are winning.
3. **Generate** — feeds your topic (+ that signal, + an optional transcript
   if you're optimizing an already-uploaded video) to **Groq** (running
   Llama 3.3 70B), which returns 5 title options, 15–20 tags, and a
   hook-first SEO description.

## Why it's not just "ask ChatGPT for tags"

Generic AI tag generators hallucinate keywords with no relationship to what
actually ranks. TagGenie grounds every suggestion in live competitor data
pulled straight from the YouTube Data API, so the output reflects real
search behavior, not guesses.

## 100% free stack

Both APIs this project uses have free tiers with no credit card required:
- **YouTube Data API v3** — free quota (10,000 units/day), plenty for a demo.
- **Groq** — free API access to fast open-weight models (Llama 3.3 70B).

## Local setup

```bash
pip install -r requirements.txt
cp .env.example .env   # then fill in your keys
streamlit run app.py
```

You'll need:
- A **YouTube Data API v3 key** — enable "YouTube Data API v3" on a project
  in Google Cloud Console and create an API key. Free.
- A **Groq API key** — sign up at console.groq.com/keys, no credit card
  needed. Free.

Both keys can also be pasted directly into the sidebar at runtime instead
of using `.env` — nothing is stored server-side.

## Deploying it as a free public website (for hackathon demo/judging)

Streamlit Community Cloud hosts Streamlit apps for free and gives you a
public URL — perfect for a hackathon submission.

1. Push this project to a public (or private) GitHub repo.
2. Go to share.streamlit.io, sign in with GitHub, and click **New app**.
3. Point it at your repo, branch (`main`), and main file (`app.py`).
4. Under **Advanced settings → Secrets**, add your keys so the app works
   out of the box for anyone visiting it (judges won't need their own keys):
   ```toml
   YOUTUBE_API_KEY = "your_key_here"
   GROQ_API_KEY = "your_key_here"
   ```
5. Click **Deploy**. You'll get a URL like
   `https://your-app-name.streamlit.app` in a couple of minutes.

That's it — no server to manage, no cost, and it stays live for demos.

## Project structure

```
taggenie/
├── app.py                  # Streamlit UI + orchestration
├── utils/
│   ├── youtube_api.py      # Competitor search + keyword extraction
│   ├── transcript.py       # Transcript fetch for existing videos
│   └── ai_generator.py     # Groq prompt + strict-JSON generation
├── requirements.txt
└── .env.example
```

## Roadmap (post-hackathon)

- One-click "Apply" that pushes the chosen title/tags/description straight
  to the video via `youtube.videos.update` (OAuth required)
- A/B title testing using YouTube Analytics API to see which option
  actually performed after publishing
- Thumbnail text suggestions generated alongside titles
- Batch mode: run against an entire channel backlog at once

## Team / Hackathon Notes

This is a working prototype — the YouTube read path (search + transcripts)
needs no OAuth, only an API key, so it's immediately usable read-only.
Writing metadata back to YouTube (the "Apply" button) is the natural next
step and would require OAuth 2.0 user consent, which we scoped out for the
hackathon timebox.
