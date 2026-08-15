"""
Pulls the transcript of an existing YouTube video (no API key required)
so creators can optimize a video they've ALREADY uploaded, not just
plan a new one.
"""

import re
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound


def extract_video_id(url_or_id: str) -> str:
    """Accepts a full YouTube URL or a bare video ID and returns the ID."""
    url_or_id = url_or_id.strip()

    patterns = [
        r"(?:v=|/)([0-9A-Za-z_-]{11}).*",
        r"youtu\.be/([0-9A-Za-z_-]{11})",
    ]
    for pattern in patterns:
        match = re.search(pattern, url_or_id)
        if match:
            return match.group(1)

    # Already looks like a bare 11-char video ID
    if re.fullmatch(r"[0-9A-Za-z_-]{11}", url_or_id):
        return url_or_id

    raise ValueError("Could not parse a YouTube video ID from that input.")


def get_transcript_text(url_or_id: str, max_chars: int = 4000) -> str:
    """Fetch and flatten a video's transcript into plain text, truncated."""
    video_id = extract_video_id(url_or_id)

    try:
        segments = YouTubeTranscriptApi.get_transcript(video_id)
    except (TranscriptsDisabled, NoTranscriptFound) as e:
        raise ValueError(f"No transcript available for this video: {e}")

    full_text = " ".join(seg["text"] for seg in segments)
    return full_text[:max_chars]
