# 5. Reflection — Generative AI Module

## What AI Did Well
- **Rapid Prototyping & UI Scaffolding:** AI helped build the Streamlit layout, Pandas filtering pipeline, and LMS CSV export structure quickly, letting me focus on validation logic and edge cases.
- **Prompt Refinement (v1 → v2):** Iterating on prompts—adding explicit JSON schemas, uniqueness rules, and negative constraints (banning `"All of the above"`)—dramatically improved output consistency.
- **Productivity Drafting:** AI produced clean initial drafts for technical summaries, trainer update emails, and presentation outlines in seconds.

## Where AI Failed
- **Environment & Framework Assumptions:** In `app.py`, AI assumed `st.secrets.get()` would safely return an empty string when `.streamlit/secrets.toml` was absent, causing a `StreamlitSecretNotFoundError` crash during local `.env` runs.
- **Strict Format & Grounding Slippage:** Without programmatic Python checks (`validate_mcqs()`), LLMs can occasionally produce duplicate options, mismatch `correct_answer` casing, or extrapolate beyond very short facts (`< 5` words).
- **Overclaiming in Summaries:** Initial AI-generated project summaries sometimes assumed extra features existed unless constrained to the actual source files.

## What I Learned
- **Always Pair LLMs with Deterministic Code:** Using Pandas for filtering/scoring and Python (`validate_mcqs()`) to enforce schema and `fact_id` grounding makes AI applications reliable.
- **Test Edge Cases Early:** Testing empty CSVs, 0-row filters, `< 5`-word facts, and contradicting facts caught issues that normal happy-path tests miss.
- **Verify Every AI Output:** Whether it is code, a summary, or an email, human-in-the-loop review against real files and test logs is essential.

## What I Will Do Differently
- **Wrap External Config & API Calls Defensively:** Always handle missing secret files, API errors, and malformed JSON gracefully from the start.
- **Document Prompt Versions & Test Results Together:** Keep a structured `test-log.md` and prompt changelog (`v1` vs `v2`) for every AI project so improvements are measurable.
- **Protect Credentials & Ground Claims:** Never expose `.env` / API keys in prompts or outputs, and verify every technical claim against actual code before sharing.
