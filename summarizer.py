from youtube_transcript_api import YouTubeTranscriptApi
from openai import OpenAI, OpenAIError
import os
from dotenv import load_dotenv
import re

# Load environment variables from a .env file (if present)
load_dotenv()


def get_client():
    """Return an OpenAI client configured with OPENAI_API_KEY.

    Raises a clear RuntimeError if the key is missing to guide the user.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is not set. Please set it in your environment or in a .env file."
        )
    return OpenAI(api_key=api_key)


def get_video_id(url):
    if "v=" in url:
        return url.split("v=")[1].split("&")[0]
    elif "youtu.be" in url:
        return url.split("/")[-1]
    else:
        raise ValueError("Invalid YouTube URL")


def fetch_transcript(url):
    video_id = get_video_id(url)
    # Use the instance API of youtube_transcript_api (installed version exposes instance methods)
    transcript = YouTubeTranscriptApi().fetch(video_id)
    # FetchedTranscript yields FetchedTranscriptSnippet objects with .text attributes
    text = " ".join(item.text for item in transcript)
    return text


def summarize_text(text, summary_type: str = "short"):
    """Summarize the provided transcript.

    summary_type: "short" -> concise summary (max 3 lines); "detailed" -> more comprehensive (max 10 lines).
    The function requests a plain text response with each line representing a separate point.
    """
    print("Transcript length:", len(text))

    if summary_type not in ("short", "detailed"):
        raise ValueError("summary_type must be 'short' or 'detailed'")

    client = get_client()

    # Set limits
    if summary_type == "short":
        max_lines = 3
        system_prompt = (
            f"Provide a concise summary of the following YouTube transcript in plain text.\n"
            f"Use short lines (each one a separate point).\n"
            f"Maximum {max_lines} lines. Do not include extra commentary or metadata."
        )
    else:  # detailed
        max_lines = 10
        system_prompt = (
            f"Provide a detailed summary of the following YouTube transcript in plain text.\n"
            f"Organize with short lines (each one a separate point or sentence).\n"
            f"Maximum {max_lines} lines. Include timestamps where applicable and avoid long paragraphs."
        )

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text},
            ],
        )
    except OpenAIError as e:
        # Surface a clear, actionable message for common issues like quota/billing
        raise RuntimeError(
            "OpenAI API error: {}. Please check your OPENAI_API_KEY, account quota, and billing permissions.".format(e)
        ) from e

    raw = response.choices[0].message.content.strip()

    # Normalize into lines and remove empty lines
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]

    # If the model returned a single paragraph (no line breaks), split into sentences as fallback
    if len(lines) == 1 and len(lines[0]) > 200:
        # Split on sentence boundaries (., ?, !)
        sentences = [s.strip() for s in re.split(r'(?<=[\.!?])\s+', lines[0]) if s.strip()]
        lines = sentences

    # Truncate to the requested maximum number of lines
    truncated = False
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        truncated = True

    result = "\n".join(lines)
    if truncated:
        result += f"\n... (truncated to {max_lines} lines)"

    return result
