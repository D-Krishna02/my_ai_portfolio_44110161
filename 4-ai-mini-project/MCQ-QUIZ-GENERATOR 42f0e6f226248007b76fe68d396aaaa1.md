# MCQ-QUIZ-GENERATOR

## **1. Problem Statement**

Creating multiple-choice questions manually from a question bank is time-consuming and requires considerable effort from teachers and students. It is also difficult to maintain consistent difficulty levels, generate meaningful distractors, and ensure that questions are relevant to the source material.

The objective of this project is to develop an **AI-powered MCQ Quiz Generator** that automatically generates multiple-choice questions from a structured question bank using the Groq LLM API. The application should allow users to upload a CSV file, filter questions by subject, topic, and difficulty, generate MCQs, attempt quizzes, view answers, calculate scores, and download the generated questions.

## **2. Solution**

The proposed solution is a web-based application developed using Python and Streamlit.

The system uses:

- **Python:** Implements the application logic and validation.
- **Streamlit:** Provides an interactive user interface.
- **Pandas:** Reads CSV files, filters records, counts questions, and calculates quiz scores.
- **Groq API:** Generates MCQs using the selected facts from the question bank.
- **JSON:** Structures the generated questions and answers.
- **CSV:** Stores the question bank and allows users to download generated MCQs.

The application validates generated questions to ensure that each question has four unique options, one correct answer, an explanation, a difficulty level, and a corresponding fact ID.

## **3. Prompts and Workflows**

### **A. Prompt workflow**

The project uses prompt instructions to guide the AI in generating accurate and structured MCQs.

**MCQ Generation Prompt:**

- Generate exactly one MCQ for each selected fact.
- Provide four unique answer options (A, B, C, D).
- Ensure that only one option is correct.
- Base the correct answer on the supplied fact.
- Provide a one-line explanation.
- Maintain the given difficulty level.
- Return the output in valid JSON format.
- Include the original fact ID.

**Prompt Improvement:**

The prompt was refined to make distractors more meaningful by instructing the AI to generate mutually exclusive alternatives related to the same concept and avoid ambiguous options.

*Note: The improved prompt is documented, but a live before-and-after retest is still pending.*

### **B. Application workflow**

- **Upload Question Bank (CSV)**
- **Validate and Preview Dataset**
- **Filter by Subject, Topic and Difficulty**
- **Send Selected Facts to Groq API**
- **Generate MCQs in JSON Format**
- **Validate Questions and Reject Invalid Outputs**
- **Attempt Quiz and Calculate Score**
- **Download Generated MCQs as CSV**

## **4. Sample Input and Output**

### **Sample input**

The application accepts a CSV question bank with the following columns:

| fact_id | subject | topic | difficulty |
| --- | --- | --- | --- |
| TEST001 | DBMS | Keys | Easy |
| TEST004 | Operating Systems | Processes | Easy |
| TEST007 | Computer Networks | Protocols | Easy |

**Sample fact:** A primary key uniquely identifies each row in a relational table and cannot contain NULL values.

### **Sample output**

**Question:** What is the main purpose of a primary key in a relational database?

A. To uniquely identify each row in a table

B. To store duplicate records

C. To establish a network connection

D. To sort records alphabetically

**Correct Answer:** A. To uniquely identify each row in a table.

**Explanation:** A primary key uniquely identifies every record in a relational table and cannot contain NULL values.

Illustrative expected output, not a question generated during a verified live Groq API run.

## **5. Test Results**

The project includes a test log documenting 12 test scenarios covering important application requirements.

| Test area | Expected result | Status |
| --- | --- | --- |
| CSV upload | Accept valid CSV | Implemented |
| Invalid CSV | Display validation error | Implemented |
| Required columns | Check column availability | Implemented |
| Duplicate fact IDs | Reject duplicate IDs | Implemented |
| Subject filtering | Display matching facts | Implemented |
| Difficulty filtering | Display selected difficulty | Implemented |
| MCQ generation | Generate questions using Groq | Implemented, live test pending |
| Option validation | Check four unique options | Implemented |
| Correct answer validation | Check answer against source fact | Implemented |
| Quiz scoring | Calculate score and percentage | Implemented |
| CSV download | Download generated questions | Implemented |
| API authentication | Handle invalid API key errors | Error handling available |

**Testing observation:** The application logic and validation checks have been implemented, but complete end-to-end testing with a valid Groq API key is still pending. Subject expert verification of 10 generated questions and actual rejection-count measurement are also pending.

**FIG.1**

![Screenshot 2026-12-07 152533.png](Screenshot_2026-12-07_152533.png)

**FIG.2**

![Screenshot 2026-12-07 152630.png](Screenshot_2026-12-07_152630.png)

**FIG.3**

![Screenshot 2026-12-07 152329.png](Screenshot_2026-12-07_152329.png)

## **6. Improvements or Future Enhancements**

The following improvements can make the project more reliable and useful:

1. **Improved question accuracy:** Introduce stronger fact-grounding checks to reduce incorrect or unrelated questions.
2. **Contradiction detection:** Identify conflicting information between facts in the question bank.
3. **Difficulty customization:** Generate questions at different levels based on the user's learning requirements.
4. **User authentication:** Add student and administrator login functionality.
5. **Performance tracking:** Maintain quiz history, scores, and progress.
6. **Database integration:** Store question banks, generated MCQs, and quiz results in a database.
7. **Multiple file formats:** Support Excel and PDF uploads in addition to CSV.
8. **Improved distractors:** Generate more realistic and conceptually relevant incorrect options.
9. **Expert validation:** Introduce a review mechanism for teachers or subject experts.
10. **Deployment:** Deploy the application using Streamlit Community Cloud to make it accessible online.

## **7. Conclusion**

The MCQ Quiz Generator demonstrates how Generative AI can automate the process of creating multiple-choice questions from a structured question bank. By combining Python, Pandas, Streamlit, and the Groq API, the project provides a workflow for question generation, validation, quiz evaluation, and CSV export. It reduces manual effort and provides a foundation for an intelligent quiz-generation system. Further testing, expert verification, and deployment will help improve its accuracy, reliability, and practical usability.