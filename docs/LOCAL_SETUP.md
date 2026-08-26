# Local Setup

## 1. Create environment
```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

macOS/Linux:
```bash
source .venv/bin/activate
```

## 2. Install
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The requirements file includes the parsers and exporters used for PDF and Excel uploads and downloads.

## 3. Configure demo mode
Copy `.env.example` to `.env`.

Keep:
```text
LLM_PROVIDER=demo
```

Demo mode requires no API key and makes no external AI calls.

For Gemini, create an API key in Google AI Studio and configure it as:

```text
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_google_ai_studio_api_key
GEMINI_MODEL=gemini-3.6-flash
```

`GEMINI_API_KEY` must be an API key. Do not paste an OAuth access token, a service-account JSON document, or a value prefixed with `Bearer `. Restart Streamlit after changing `.env` because settings are cached for the process.

## 4. Run tests
```bash
pytest -q
```

## 5. Run application
```bash
streamlit run ui/streamlit_app.py
```

Open the URL displayed by Streamlit.

## 6. Move to real AI
Only after local testing and organizational approval, change `LLM_PROVIDER` and configure the corresponding secret.

Never commit `.env`.
