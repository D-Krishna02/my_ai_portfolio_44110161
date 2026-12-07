# AI-30: MCQ Quiz Generator from Question Bank

A full-stack Streamlit + Pandas + Groq AI web application that converts a verified, topic-wise CSV question bank into ready-to-use Multiple Choice Questions (MCQs) with answers, one-line explanations, difficulty tags, interactive quiz scoring, and LMS-ready CSV export.

---

## 1. Problem & Dataset Source

- **Problem:** Technical trainers and educators often maintain short verified facts or definitions per topic, but manually writing multiple-choice questions with plausible distractors and explanations is time-consuming.
- **Dataset:** `data/topic_facts.csv` (100 rows, exceeding the 80-row minimum), generated synthetically via `generate_data.py` with verified Computer Science fundamentals across 5 domains:
  - **DBMS** (20 facts)
  - **Operating Systems** (20 facts)
  - **Computer Networks** (20 facts)
  - **Data Structures & Algorithms** (20 facts)
  - **Machine Learning & AI** (17 facts)
  - **Edge Cases** (3 facts: 1 very short fact + 2 contradicting facts for AI-30 testing)
- **Schema:** `fact_id`, `subject`, `topic`, `fact`, `difficulty` (`Easy` / `Medium` / `Hard`).

---

## 2. AI Workflow & Prompts

```text
CSV Upload / Default Load
        │
        ▼
Pandas Validation & Filtering (subject, topic, difficulty + stats)
        │  (Computes all counts/averages; flags short & contradicting facts)
        ▼
Groq API Call (openai/gpt-oss-20b) — ONLY filtered rows & 4 required columns
        │
        ▼
Python Critical-Rule Validator (4 unique options, 1 matching answer, valid fact_id)
        │  (Rejects invalid MCQs & computes Rejection Rate %)
        ▼
Quiz Preview (Answer Reveal) · Take Quiz Mode (Pandas Scoring) · LMS CSV Export
```

All system and user prompts (v1 baseline and v2 improved) are documented in [`prompts/prompts.md`](prompts/prompts.md).

---

## 3. Model Name Used

- **Provider:** Groq API (`groq` Python SDK)
- **Model:** `openai/gpt-oss-20b`
- **API Key Handling:** Loaded securely from `st.secrets["GROQ_API_KEY"]` or `.env` (`os.getenv("GROQ_API_KEY")`). Zero hardcoded secrets.

---

## 4. Test Results (Pass / Fail)

Full details of all 10 test cases—including normal runs, empty/invalid CSV handling, empty filter handling, very short fact (`FACT098`), contradicting facts (`FACT099` vs `FACT100`), and validator rejection checks—are recorded in [`test-log.md`](test-log.md).

- **Local Validation & Pandas Unit Checks:** Passed (CSV validation, Pandas filtering, edge-case detector, and Python MCQ validator rejecting duplicate options, missing answers, and hallucinated `fact_id`s).
- **Live Groq API Tests (Tests 1–7):** Run in VS Code with your `GROQ_API_KEY` and record final pass/fail counts and rejection rate % in `test-log.md`.

---

## 5. Prompt Improvement & Re-Test

- **Change Made:** Tightened the system prompt from v1 to v2 (`prompts/prompts.md`) to enforce character-for-character matching between `correct_answer` and `options`, disallow `"All of the above"` / `"None of the above"`, and strictly scope very short facts (`< 5 words`) so the model does not invent outside claims.
- **Re-Test:** Update `test-log.md` after running Test #6 (`FACT098`) and Test #1 on your live Groq API key to report the exact before/after rejection rate honestly.

---

## 6. Responsible AI Checks

- **Strict Grounding & Validation:** Every MCQ is validated in Python for exactly 4 unique options, 1 matching correct answer, and a verified `fact_id` from the filtered Pandas DataFrame.
- **Rejection Rate Transparency:** The UI reports Total Returned, Valid Accepted, Rejected Count, and Rejection Rate %, with an expandable log explaining why any MCQ was rejected.
- **Edge-Case Warnings:** Very short facts (`< 5 words`) and opposing/contradicting facts within the same topic are flagged in the UI before quiz publication.
- **Subject-Matter Expert Review:** `test-log.md` includes a 10-question SME verification checklist.
- **No Sensitive Data:** The dataset contains only synthetic, public CS educational facts—no personal, student PII, or confidential data.

---

## 7. Run Locally in VS Code

1. Open the `ai-30-mcq-quiz-generator` folder in **VS Code**.
2. Get a free API key from [console.groq.com](https://console.groq.com) and paste it into `.streamlit/secrets.toml`:
   ```toml
   GROQ_API_KEY = "gsk_your_real_key_here"
   ```
   *(Never commit `.streamlit/secrets.toml` or `.env` — both are blocked by `.gitignore`.)*
3. Open a VS Code terminal and run:
   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```
4. *(Optional)* Regenerate the 100-row CSV dataset anytime with:
   ```bash
   python generate_data.py
   ```

---

## 8. Live App Link

- **Streamlit Community Cloud:** `[PASTE YOUR STREAMLIT.APP URL HERE AFTER DEPLOYING]`
