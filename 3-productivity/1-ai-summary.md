# Productivity Sample 1 — AI-Made Technical Summary

**Prompt Used:** *"Summarize the workflow, dataset, validation rules, and features of my AI-30 MCQ Quiz Generator (`app.py`) in concise bullet points."*

## AI-Generated Output

**AI-30: MCQ Quiz Generator — Project Summary**
- **Tech Stack & Model:** Built with Python, Streamlit, Pandas, and the Groq API (`openai/gpt-oss-20b`) returning structured JSON.
- **Dataset & Filtering:** Loads `data/topic_facts.csv` (100 rows across CS subjects, plus edge cases) or user-uploaded CSVs, validates the 5 required columns (`fact_id`, `subject`, `topic`, `fact`, `difficulty`), and filters rows in Pandas before calling the LLM.
- **Edge-Case Detection:** Flags very short facts (`< 5` words, e.g., `FACT098`) and opposing-term contradictions within the same topic (e.g., `FACT099` vs `FACT100`) before generation.
- **Anti-Hallucination & Validation:** Python's `validate_mcqs()` verifies each generated MCQ has a valid `fact_id` from the filtered dataset, 4 unique non-empty options, and an exact matching `correct_answer`, reporting the rejection rate in the UI.
- **Quiz & Export:** Supports Quiz Preview with answer reveal, Interactive Quiz Mode with Pandas scoring, and LMS-ready CSV export.

---

## What I Verified

- Checked `app.py` to confirm the exact model name (`openai/gpt-oss-20b`), required columns (`fact_id`, `subject`, `topic`, `fact`, `difficulty`), and `< 5` word threshold in `detect_edge_cases()`.
- Verified in `test-log.md` that `data/topic_facts.csv` contains 100 rows (97 CS facts + 3 edge-case facts `FACT098`, `FACT099`, `FACT100`).
- Confirmed that every listed UI mode (Preview, Interactive Quiz, and LMS CSV export) is implemented in `app.py`.
