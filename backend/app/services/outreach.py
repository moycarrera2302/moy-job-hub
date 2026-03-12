"""
Outreach Message Generator — MoyJobHub
Generates personalized follow-up emails and LinkedIn messages
using contact context and profile data.
"""
from app.models import Contact, Job, Profile, Company


def generate_outreach(
    contact: Contact,
    profile: Profile,
    job: Job | None = None,
    company: Company | None = None,
    purpose: str = "follow_up",
    channel: str = "email",
    tone: str = "professional_friendly",
) -> dict:
    """
    Generate a personalized outreach message.

    Returns: {"subject": str | None, "body": str, "channel": str}
    """
    contact_name = contact.first_name
    my_name = profile.full_name.split()[0] if profile.full_name else "Moy"

    # Build context pieces
    how_met = contact.how_we_met or "we connected recently"
    discussed = contact.what_we_discussed or ""
    their_title = contact.title or "your role"
    company_name = company.name if company else "your company"

    if purpose == "follow_up" and not job:
        subject = f"Great connecting with you, {contact_name}"
        body = _follow_up_template(
            contact_name, my_name, how_met, discussed, their_title, company_name, tone
        )

    elif purpose == "warm_intro" and job:
        subject = f"Interested in the {job.title} role at {company_name}"
        body = _warm_intro_template(
            contact_name, my_name, how_met, job, company_name, profile, tone
        )

    elif purpose == "thank_you":
        subject = f"Thank you, {contact_name}!"
        body = _thank_you_template(contact_name, my_name, how_met, discussed, tone)

    elif purpose == "cold_outreach":
        subject = f"Quick question about {company_name}"
        body = _cold_outreach_template(
            contact_name, my_name, their_title, company_name, profile, tone
        )
    else:
        subject = f"Following up — {my_name}"
        body = _follow_up_template(
            contact_name, my_name, how_met, discussed, their_title, company_name, tone
        )

    # Adapt for LinkedIn (no subject, shorter)
    if channel == "linkedin":
        subject = None
        # Trim to ~300 chars for LinkedIn message
        if len(body) > 500:
            paragraphs = body.split("\n\n")
            body = "\n\n".join(paragraphs[:2])
            body += f"\n\nWould love to connect further!\n\nBest,\n{my_name}"

    return {
        "subject": subject,
        "body": body,
        "channel": channel,
        "contact_name": contact.full_name,
        "purpose": purpose,
    }


def _follow_up_template(name, my_name, how_met, discussed, title, company, tone):
    return f"""Hi {name},

It was great meeting you — {how_met}. I really enjoyed our conversation{f' about {discussed}' if discussed else ''}.

I'm currently finishing my Master's at Notre Dame's ESTEEM program (graduating May 2026), where I've been bridging engineering, business, and technology. I'm particularly interested in learning more about {title} at {company} and the challenges your team is working on.

Would you have 15 minutes for a quick call or coffee chat? I'd love to hear more about your work and share what I've been building.

Looking forward to staying in touch!

Best,
{my_name}"""


def _warm_intro_template(name, my_name, how_met, job, company, profile, tone):
    skills = ", ".join(profile.skills[:3]) if profile.skills else "product development and engineering"
    return f"""Hi {name},

Hope you're doing well! We {how_met}, and I've really valued our connection.

I noticed that {company} has an opening for {job.title}{f' ({job.location})' if job.location else ''}. Given my background in {skills} and my current work at Notre Dame's ESTEEM program, I think this could be a strong fit.

Would you be open to a quick conversation about the role or the team? I'd also welcome any advice on how best to position my application.

Either way, I appreciate your time and hope we can stay connected.

Best,
{my_name}"""


def _thank_you_template(name, my_name, how_met, discussed, tone):
    return f"""Hi {name},

Just wanted to send a quick thank you for taking the time to chat{f' about {discussed}' if discussed else ''}. Your insights were incredibly valuable.

I'll definitely follow up on the points you mentioned. If there's ever anything I can help with on my end, please don't hesitate to reach out.

Thanks again!

Best,
{my_name}"""


def _cold_outreach_template(name, my_name, title, company, profile, tone):
    headline = profile.headline or "engineering and product development"
    return f"""Hi {name},

I hope this message finds you well. My name is {my_name} — I'm a mechatronics engineer currently completing my Master's at Notre Dame's ESTEEM program, focused on {headline}.

I've been following {company}'s work and I'm really impressed by what the team is building. As someone with experience in {', '.join(profile.target_industries[:2]) if profile.target_industries else 'hardware and technology'}, I'd love to learn more about {title} and the challenges your team faces.

Would you be open to a brief 15-minute conversation? I promise to be respectful of your time.

Thank you for considering!

Best,
{my_name}"""
