# PhishGuard: Email Phishing Detector

An IT Security coursework project that uses a Claude language model to assess whether an email is phishing. It returns a verdict, a risk score out of 100, a plain-English summary and the evidence behind each warning sign.

It looks for spoofed or lookalike domains, deceptive links, requests for credentials, urgency tactics and generic greetings.

## Files

- [`phishguard.py`](./phishguard.py): command-line tool
- [`index.html`](./index.html): web interface prototype, with sample emails

## Run the command-line tool

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-key"      # PowerShell: $env:ANTHROPIC_API_KEY="your-key"
python phishguard.py
```

## Limitations

- **The web page is an interface prototype.** It has no API key, so its Analyze button returns an error. A working version needs a small backend that keeps the key off the page.
- Email text is sent to an external API, so do not use it with confidential messages.
- The model can be wrong, and has not been benchmarked on a labelled dataset. Treat the result as a second opinion.
