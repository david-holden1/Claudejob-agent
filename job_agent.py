import os, smtplib, anthropic
from email.message import EmailMessage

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

client = anthropic.Anthropic()
resp = client.messages.create(
    model=os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-5"),
    max_tokens=4000,
    tools=[{"type": "web_search_20250305", "name": "web_search", "max_uses": 15}],
    messages=[{"role": "user", "content": PROMPT}],
)
body = "\n".join(b.text for b in resp.content if b.type == "text")

msg = EmailMessage()
msg["Subject"] = "Fresh contract and part-time leads"
msg["From"] = msg["To"] = os.environ["GMAIL_USER"]
msg.set_content(body)
with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
    s.login(os.environ["GMAIL_USER"], os.environ["GMAIL_APP_PASSWORD"])
    s.send_message(msg)
