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

## 3. Configure demo mode
Copy `.env.example` to `.env`.

Keep:
```text
LLM_PROVIDER=demo
```

Demo mode requires no API key and makes no external AI calls.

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
