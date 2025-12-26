from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
from summarizer import fetch_transcript, summarize_text
import os

load_dotenv()

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/summarize', methods=['POST'])
def summarize():
    data = request.get_json() or {}
    url = data.get('url')
    summary_type = data.get('summary_type', 'short')

    if not url:
        return jsonify({'error': 'Missing "url" in request body.'}), 400

    try:
        transcript = fetch_transcript(url)
    except Exception as e:
        return jsonify({'error': f'Failed to fetch transcript: {e}'}), 400

    try:
        summary = summarize_text(transcript, summary_type=summary_type)
    except Exception as e:
        return jsonify({'error': f'Failed to summarize: {e}'}), 500

    return jsonify({'summary': summary})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='127.0.0.1', port=port, debug=True)
