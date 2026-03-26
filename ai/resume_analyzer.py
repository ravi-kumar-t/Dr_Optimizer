import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key,
)


def analyze_resume(resume_text, jd_text):

    prompt = f"""
You are an ATS resume analyzer.

Compare the RESUME and JOB DESCRIPTION.

Provide:

1. Match Score (0-10)
2. Missing Skills
3. Strengths of the resume
4. Suggestions to improve the resume

RESUME:
{resume_text}

JOB DESCRIPTION:
{jd_text}
"""

    response = client.chat.completions.create(
        model="google/gemini-2.0-flash-lite-001",
        messages=[
            {"role": "user", "content": prompt}
        ],
        max_tokens=800
    )

    return response.choices[0].message.content