# 2. AI Coding — Bug Found & Fixed

**Project Context:** AI-30: MCQ Quiz Generator from Question Bank (`mini_project/mini_project/app.py`)

## 1. Code Written by AI (Initial Version)

When building the Streamlit app to read `GROQ_API_KEY` from either Streamlit Cloud secrets or a local `.env` file, the AI generated this helper function:

```python
def get_groq_api_key() -> str:
    key = st.secrets.get("GROQ_API_KEY", "")
    if not key:
        key = os.getenv("GROQ_API_KEY", "")
    return key.strip()
```

## 2. Bug Found

**`StreamlitSecretNotFoundError` crash when running locally without `.streamlit/secrets.toml`.**

The AI assumed `st.secrets.get("GROQ_API_KEY", "")` behaves like a normal Python dictionary and returns `""` when no secrets file exists. In Streamlit, accessing `st.secrets` when `.streamlit/secrets.toml` is missing raises `StreamlitSecretNotFoundError`, crashing the app before it ever reaches the `os.getenv("GROQ_API_KEY", "")` fallback. It also did not filter out placeholder strings like `"your_groq_api_key_here"`.

## 3. How I Found It

I ran `streamlit run app.py` locally with my API key stored in `.env` (without creating `.streamlit/secrets.toml`) and immediately hit a `StreamlitSecretNotFoundError` traceback in the browser.

## 4. The Fix

Wrapped `st.secrets.get(...)` in a `try/except Exception` block so local runs cleanly fall back to `os.getenv("GROQ_API_KEY", "")`, and added a placeholder check in `app.py`:

```python
def get_groq_api_key() -> str:
    """Safely read GROQ_API_KEY from st.secrets or environment variables (.env)."""
    key = ""
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        key = ""

    if not key:
        key = os.getenv("GROQ_API_KEY", "")

    key = str(key).strip()
    placeholder_values = {
        "",
        "your_groq_api_key_here",
        "gsk_paste_your_real_key_here",
        "gsk_your_real_key_here",
    }
    if key in placeholder_values:
        return ""
    return key
```

**Result:** The app now runs seamlessly both locally (using `.env`) and on Streamlit Community Cloud (using `st.secrets`), and warns clearly if a placeholder key is left in config.
