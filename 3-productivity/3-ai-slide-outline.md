# Productivity Sample 3 — AI-Generated Slide Outline

**Prompt Used:** *"Create a 6-slide presentation outline for demonstrating my AI-30 MCQ Quiz Generator mini-project to my trainer."*

## AI-Generated Output

1. **Slide 1 — Title & Problem Statement**
   - AI-30: MCQ Quiz Generator from Question Bank
   - Problem: Manually writing grounded MCQs with plausible distractors from study facts is slow and prone to inconsistency.
2. **Slide 2 — Architecture & Tech Stack**
   - Streamlit UI → Pandas Filtering & Edge-Case Checks → Groq API (`openai/gpt-oss-20b` JSON mode) → Python Validator → Quiz & LMS CSV Export.
3. **Slide 3 — Prompt Engineering (v1 → v2)**
   - Enforcing strict JSON schema, banning `"All of the above"` / `"None of the above"`, and adding Rule 7 for short facts (`< 5` words).
4. **Slide 4 — Responsible AI & Validation Checks**
   - `detect_edge_cases()` flags short facts (`FACT098`) and contradicting pairs (`FACT099` vs `FACT100`).
   - `validate_mcqs()` rejects invented `fact_id`s, duplicate options, or mismatched answers.
5. **Slide 5 — Testing & Live Demo**
   - 10 test cases across DBMS, OS, Computer Networks, DSA, ML, and edge cases (`test-log.md`).
   - Live demo of Quiz Preview, Interactive Quiz Mode, and LMS CSV export.
6. **Slide 6 — Learnings & Future Improvements**
   - Importance of deterministic Python validation around LLM outputs; future support for PDF/DOCX question banks and difficulty balancing.

---

## What I Verified

- Checked that every function name (`detect_edge_cases()`, `validate_mcqs()`) and fact ID (`FACT098`, `FACT099`, `FACT100`) matches `app.py` and `test-log.md`.
- Kept unimplemented features (like PDF/DOCX input) strictly in "Future Improvements" on Slide 6 so nothing unbuilt is claimed.
- Verified the 6-slide flow covers problem, solution, prompt improvement, Responsible AI, and testing as required by the T.I.M.E. guide.
