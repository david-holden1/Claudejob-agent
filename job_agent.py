import os, smtplib
from email.message import EmailMessage
from google import genai
from google.genai import types

PROMPT = """Find up to 15 job leads posted in the past 24 hours.
Sources: Jobright, LinkedIn, Indeed, plus company career pages.
Only US clients, no Indian recruiters. Remote.
Prefer 1099, contract or part-time; a strong full-time role is okay.
Stacks: AI/ML, DevOps, AWS, SRE, Azure, cloud infrastructure, MERN,
full stack, forward deployed engineering.
Open each individual posting page. Skip it if the date, the company
or the recruiter name cannot be verified. No search-result pages.
For each lead give: company, title, pay, type, posted date,
recruiter or contact, direct link."""

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
resp = client.models.generate_content(
    model=os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite"),
    contents=PROMPT,
    config=types.GenerateContentConfig(
        tools=[
            types.Tool(google_search=types.GoogleSearch()),
            types.Tool(url_context=types.UrlContext()),
        ]
    ),
)
body = resp.text or "No verified leads found today."

msg = EmailMessage()
msg["Subject"] = "Fresh contract and part-time leads"
msg["From"] = msg["To"] = os.environ["GMAIL_USER"]
msg.set_content(body)
with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
    s.login(os.environ["GMAIL_USER"], os.environ["GMAIL_APP_PASSWORD"])
    s.send_message(msg)
