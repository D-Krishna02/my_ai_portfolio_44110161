# Productivity Sample 2 — AI-Drafted Professional Email

**Prompt Used:** *"Write a concise, professional email to my trainer sharing that my AI-30 MCQ Quiz Generator mini-project is deployed on Streamlit and ready for evaluation, mentioning the GitHub repo and test cases."*

## AI-Generated Output

**Subject:** AI-30 MCQ Quiz Generator — Mini-Project & Portfolio Update

Dear Training Team,

I am writing to share that my **AI-30: MCQ Quiz Generator from Question Bank** mini-project is complete, deployed on Streamlit Community Cloud, and added to my GitHub AI portfolio.

**Links:**
- **GitHub Portfolio:** https://github.com/D-Krishna02/my_ai_portfolio_44110161
- **Live Streamlit App:** https://myaiportfolio44110161-en3tcvvfeomeimrgegtaqk.streamlit.app/

**Highlights:**
- Validates uploaded/default CSV question banks using Pandas before calling the Groq API (`openai/gpt-oss-20b`).
- Enforces strict Python validation (4 unique options, exact `correct_answer` match, and `fact_id` anti-hallucination check) with rejection-rate reporting.
- Includes 10 documented test cases covering normal subjects, short-fact grounding, and contradiction detection (`test-log.md`).

Please let me know if you need any additional details for the review.

Best regards,
Dhivya Krishna Venkatesan
B.E-CSE

---

## What I Verified

- Verified both URLs (`https://github.com/D-Krishna02/my_ai_portfolio_44110161` and the Streamlit app URL from `mini_project/README.md`) are accurate.
- Checked that no Groq API keys, `.env` secrets, or `secrets.toml` contents were included in the email.
- Confirmed the model ID (`openai/gpt-oss-20b`) and test count (10 test cases in `test-log.md`) match the actual project files.
