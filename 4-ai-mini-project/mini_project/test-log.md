# Test Log — AI-30: MCQ Quiz Generator from Question Bank

**Model:** `openai/gpt-oss-20b` (via Groq API)  
**Dataset:** `data/topic_facts.csv` (100 rows: 97 CS facts + 3 edge-case facts)

> **How to complete after adding your Groq API key in VS Code:**  
> Run `streamlit run app.py`, execute Tests 1–10 in your browser, and update the **Actual Result (Pass/Fail)** and **Notes** columns with your observed rejection counts and live results. Automated Python/Pandas validation checks (CSV schema, Pandas filters, edge-case detector, and strict MCQ validator) have already been verified locally.

## 10 Test Cases

| Test # | Category | Input / Filter Configuration | Expected Result | Actual Result (Pass/Fail) | Notes |
| :---: | :--- | :--- | :--- | :---: | :--- |
| 1 | Normal | Subject: `DBMS`, Topic: `Normalization`, Difficulty: `All`, Count: `4` | Generates 4 valid MCQs (1NF, 2NF, 3NF, BCNF), 4 unique options each, 0% rejection | *Pending live Groq run* | Verify in Quiz Preview + Answer Reveal |
| 2 | Normal | Subject: `OS`, Topic: `Deadlocks`, Difficulty: `All`, Count: `2` | Generates 2 valid MCQs (Coffman conditions, Banker's Algorithm) with 1-line explanations | *Pending live Groq run* | Check distractors against source fact |
| 3 | Normal | Subject: `Computer Networks`, Topic: `Transport Layer`, Difficulty: `Easy`, Count: `3` | Pandas filters to Easy Transport Layer facts only (TCP, UDP, 3-way handshake); 3 MCQs | *Pending live Groq run* | Confirm Pandas count = 3 |
| 4 | Normal | Subject: `DSA`, Topic: `Graphs`, Difficulty: `Medium`, Count: `2` | Generates 2 Medium Graph MCQs (Dijkstra, Kruskal); Take Quiz mode scores accurately | *Pending live Groq run* | Test Take Quiz & LMS CSV download |
| 5 | Normal | Subject: `Machine Learning`, Topic: `Evaluation`, Difficulty: `All`, Count: `3` | Generates 3 MCQs (Overfitting, Precision/Recall, F1-score); valid LMS CSV export | *Pending live Groq run* | Open exported CSV in VS Code/Excel |
| 6 | Edge Case (Required) | Subject: `Edge Cases`, Topic: `Short Fact Test` (`FACT098`: `"RAM is volatile."`) | App warns `< 5 words`; generates 1 strictly grounded MCQ without hallucinating extra facts | *Pending live Groq run* | Tests AI-30 very short fact edge case |
| 7 | Edge Case (Required) | Subject: `Edge Cases`, Topic: `Contradiction Test` (`FACT099` vs `FACT100` on TCP) | App flags 🚨 contradiction warning before AI call; trainer alerted to resolve conflict | *Pending live Groq run* | Tests AI-30 contradicting facts edge case |
| 8 | Edge Case (CSV Error) | Upload an empty CSV or a CSV missing the `fact` column | App shows clear `st.error()` listing missing columns and does not crash or call Groq | **Pass** (verified locally) | Verified via `load_and_validate_csv()` |
| 9 | Edge Case (Empty Filter) | Select Subject: `DBMS`, Topic: `SQL`, Difficulty: `Hard` (0 matching rows) | Pandas detects 0 rows, shows `st.warning()`, and blocks Groq API call | **Pass** (verified locally) | Zero wasted API calls |
| 10 | Edge Case (Validator Rejection) | Simulated AI JSON containing duplicate options, missing answer, or invented `fact_id` (`FACT999`) | Python validator rejects invalid MCQs and accurately reports Rejection Rate % in UI | **Pass** (verified locally) | Verified via `validate_mcqs()` unit test |

---

## Prompt Improvement & Re-Test (1 Change)

- **Change Made:** Upgraded the system prompt from **v1** to **v2** (see `prompts/prompts.md`) by adding explicit character-for-character matching rules for `correct_answer` against `options`, banning `"All of the above"` / `"None of the above"`, and adding Rule 7 to strictly scope very short facts (`< 5 words`) without inventing external claims.
- **Re-Test Outcome (Honest Assessment):** *(Re-run Test #6 and Test #1 after your first live Groq test and record honestly here whether rejection rate dropped and short-fact grounding improved—e.g., "Reduced validation rejections from X% to 0% and prevented hallucinated details on FACT098.")*

---

## Subject-Matter Expert Verification (10 Questions)

| # | `fact_id` | Subject / Topic | Answer Supported by Fact? (Yes/No) | Distractors Clearly Wrong? (Yes/No) | Reviewer Notes |
| :---: | :--- | :--- | :---: | :---: | :--- |
| 1 | FACT001 | DBMS / Normalization | *To verify* | *To verify* | |
| 2 | FACT005 | DBMS / Keys | *To verify* | *To verify* | |
| 3 | FACT021 | OS / Processes | *To verify* | *To verify* | |
| 4 | FACT026 | OS / Deadlocks | *To verify* | *To verify* | |
| 5 | FACT041 | Computer Networks / OSI Model | *To verify* | *To verify* | |
| 6 | FACT044 | Computer Networks / Transport Layer | *To verify* | *To verify* | |
| 7 | FACT061 | DSA / Arrays & Lists | *To verify* | *To verify* | |
| 8 | FACT069 | DSA / Sorting | *To verify* | *To verify* | |
| 9 | FACT081 | Machine Learning / Fundamentals | *To verify* | *To verify* | |
| 10 | FACT098 | Edge Cases / Short Fact Test | *To verify* | *To verify* | |
