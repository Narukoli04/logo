from __future__ import annotations
from typing import List
from jinja2 import Template
import httpx
from app.config import settings

RESUME_TEMPLATE = Template(
    """
# {{ name }}

- Email: {{ email }}{% if phone %}
- Phone: {{ phone }}{% endif %}

## Summary
{{ summary or "Results-driven professional seeking to contribute expertise to dynamic teams." }}

## Skills
{% for skill in skills %}- {{ skill }}
{% endfor %}

## Experience
{% if experiences|length == 0 %}- Describe your most impactful roles and achievements.
{% else %}{% for item in experiences %}- {{ item }}
{% endfor %}{% endif %}

## Education
{% if education|length == 0 %}- List your degrees, certifications, or coursework.
{% else %}{% for item in education %}- {{ item }}
{% endfor %}{% endif %}
""".strip()
)


async def generate_resume_markdown(
    name: str,
    email: str,
    phone: str | None,
    summary: str | None,
    skills: List[str],
    experiences: List[str],
    education: List[str],
) -> str:
    if settings.openai_api_key:
        try:
            prompt = (
                "Create a concise, ATS-friendly resume in GitHub-flavored Markdown using the data. "
                "Include sections for Summary, Skills, Experience, and Education. "
                f"Data: name={name}, email={email}, phone={phone}, summary={summary}, "
                f"skills={skills}, experiences={experiences}, education={education}."
            )
            headers = {
                "Authorization": f"Bearer {settings.openai_api_key}",
                "Content-Type": "application/json",
            }
            payload = {
                "model": settings.openai_model,
                "messages": [
                    {"role": "system", "content": "You are an expert resume writer."},
                    {"role": "user", "content": prompt},
                ],
            }
            async with httpx.AsyncClient(timeout=30.0) as client:
                res = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers=headers,
                    json=payload,
                )
                res.raise_for_status()
                data = res.json()
                text = data["choices"][0]["message"]["content"].strip()
                return text
        except Exception:
            pass
    return RESUME_TEMPLATE.render(
        name=name,
        email=email,
        phone=phone,
        summary=summary,
        skills=skills,
        experiences=experiences,
        education=education,
    )