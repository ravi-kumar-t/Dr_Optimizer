from openai import OpenAI

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key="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",
)


def improve_resume(resume_text, jd_text):

    prompt = f"""
You are an ATS Resume Optimization AI.

Improve the following RESUME so it better matches the JOB DESCRIPTION.

Rules:
- Add missing keywords
- Improve bullet points
- Keep information truthful
- Make it ATS friendly
- Improve clarity and impact

Return the FULL improved resume.

RESUME:
{resume_text}

JOB DESCRIPTION:
{jd_text}
"""

    response = client.chat.completions.create(
        model="google/gemini-2.0-flash-lite-001",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1200
    )

    return response.choices[0].message.content