from summarizer import fetch_transcript, summarize_text
from dotenv import load_dotenv
import sys

load_dotenv()

if __name__ == "__main__":
    url = input("Enter YouTube video URL: ")

    # Prompt for summary length
    choice = input("Choose summary type — short or detailed? (s/d) [s]: ").strip().lower()
    if choice in ("", "s", "short"):
        summary_type = "short"
    elif choice in ("d", "detailed"):
        summary_type = "detailed"
    else:
        print("Invalid choice. Please enter 's' for short or 'd' for detailed.")
        sys.exit(1)

    try:
        transcript_text = fetch_transcript(url)
        print(f"Generating a {summary_type} summary...")
        summary = summarize_text(transcript_text, summary_type=summary_type)

        print("\n===== SUMMARY =====\n")
        print(summary)

    except Exception as e:
        print("Error:", e)
