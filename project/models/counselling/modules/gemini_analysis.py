import warnings
import google.generativeai as genai

# Suppress deprecation warnings
warnings.filterwarnings('ignore', category=FutureWarning)

# Put your Gemini API key here
genai.configure(api_key="AIzaSyD4feKfSQ5V9MTm_v65gE5MRq23ZxNoi6Q")

model = genai.GenerativeModel("gemini-2.5-flash")


def generate_ai_report(student, answers, blink_rate):

    # Convert questions & answers into readable text
    qa_text = ""

    for q, a in answers:
        qa_text += f"\nQuestion: {q}\nAnswer: {a}\n"

    # Full AI prompt
    prompt = f"""
You are a professional psychological counsellor specializing in student mental health.

Analyze the following counselling session data and generate a detailed counselling report.

Student Information:
Name: {student['name']}
Roll Number: {student['roll']}
Department: {student['dept']}
Year: {student['year']}

Behaviour Indicators:
Blink Rate Observed: {blink_rate} blinks during session

Student Responses:
{qa_text}

Tasks:
1. Analyse the student's emotional condition
2. Estimate stress level (Low / Moderate / High)
3. Estimate anxiety level
4. Identify behavioural observations
5. Suggest improvement activities for the student
6. Provide academic performance advice
7. Provide mental wellness guidance
8. Suggest actions for the counsellor
9. Recommend next steps for monitoring the student

Generate a detailed professional counselling report of at least TWO PAGES.

Use clear headings such as:
- Psychological Assessment
- Behaviour Observations
- Student Improvement Activities
- Academic Advice
- Mental Wellness Advice
- Counsellor Recommended Actions
- Future Monitoring Plan
"""

    response = model.generate_content(prompt)

    return response.text