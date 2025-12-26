document.getElementById('summarizeBtn').addEventListener('click', async () => {
  const url = document.getElementById('url').value.trim();
  const summaryType = document.getElementById('summary').value;
  const btn = document.getElementById('summarizeBtn');
  const status = document.getElementById('status');
  const result = document.getElementById('result');

  result.textContent = '';
  status.textContent = '';

  if (!url) {
    status.textContent = 'Please provide a YouTube URL.';
    return;
  }

  btn.disabled = true;
  status.textContent = 'Fetching transcript and generating summary...';

  try {
    const resp = await fetch('/summarize', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url, summary_type: summaryType }),
    });

    const data = await resp.json();

    if (!resp.ok) {
      status.textContent = data.error || `Error: ${resp.statusText}`;
    } else {
      status.textContent = 'Summary generated';
      result.textContent = data.summary;
    }
  } catch (err) {
    status.textContent = `Error: ${err.message}`;
  } finally {
    btn.disabled = false;
  }
});