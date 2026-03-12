"""
MoyJobHub — Seed Script
Populates with Moy's actual networking data.

Run: python -m app.seed
"""
import asyncio
from datetime import datetime, timedelta, timezone

from app.database import engine, async_session
from app.models import Base, Company, Contact, ContactSource, ContactWarmth, RelationshipStrength
from app.models import Interaction, InteractionType, Job, JobStatus, Profile


async def seed():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as db:
        now = datetime.now(timezone.utc)

        # ═══════════════════════════════════════════════════════════════
        # COMPANIES
        # ═══════════════════════════════════════════════════════════════

        zendesk = Company(
            name="Zendesk",
            domain="zendesk.com",
            industry="SaaS / Customer Experience",
            size="enterprise",
            location="San Francisco, CA",
            website="https://www.zendesk.com",
            careers_url="https://www.zendesk.com/jobs/",
            greenhouse_board_token="zendesk",
            is_target=True,
            notes="Visited during SV Spring Break trip. Met Mimy in Office of the President.",
        )

        airbnb = Company(
            name="Airbnb",
            domain="airbnb.com",
            industry="Travel / Marketplace",
            size="enterprise",
            location="San Francisco, CA",
            website="https://www.airbnb.com",
            careers_url="https://careers.airbnb.com",
            greenhouse_board_token="airbnb",
            is_target=True,
            notes="Office visit during SV Spring Break trip.",
        )

        astranis = Company(
            name="Astranis",
            domain="astranis.com",
            industry="Aerospace / Satellites",
            size="mid",
            location="San Francisco, CA",
            website="https://www.astranis.com",
            careers_url="https://www.astranis.com/careers",
            greenhouse_board_token="astranis",
            is_target=True,
            notes="Office visit during SV Spring Break trip. Hardware + software company — great fit.",
        )

        zema = Company(
            name="Zema Global",
            domain="zemaglobal.com",
            industry="Energy / Data Analytics",
            size="mid",
            location="Calgary, Canada (remote-friendly)",
            website="https://www.zemaglobal.com",
            is_target=True,
            notes="Steve Broad (VP PM) was on speaker panel. Mentorship outreach opportunity.",
        )

        hashicorp = Company(
            name="HashiCorp",
            domain="hashicorp.com",
            industry="Cloud Infrastructure / DevOps",
            size="enterprise",
            location="San Francisco, CA",
            greenhouse_board_token="hashicorp",
            is_target=True,
        )

        endor_labs = Company(
            name="Endor Labs",
            domain="endorlabs.com",
            industry="Security / DevSecOps",
            size="startup",
            location="Palo Alto, CA",
            is_target=True,
        )

        bloomreach = Company(
            name="Bloomreach",
            domain="bloomreach.com",
            industry="E-commerce / AI",
            size="mid",
            location="Mountain View, CA",
            greenhouse_board_token="bloomreach",
            is_target=True,
        )

        plug_and_play = Company(
            name="Plug and Play Tech Center",
            domain="plugandplaytechcenter.com",
            industry="Venture Capital / Accelerator",
            size="mid",
            location="Sunnyvale, CA",
            is_target=False,
            notes="Speaker panel event host.",
        )

        whirlpool = Company(
            name="Whirlpool Corporation",
            domain="whirlpool.com",
            industry="Consumer Appliances / Manufacturing",
            size="enterprise",
            location="Benton Harbor, MI",
            greenhouse_board_token="whirlpool",
            is_target=True,
            notes="Connected via Nicole Fittante and Professor Ellen Dutton.",
        )

        moog = Company(
            name="Moog Inc.",
            domain="moog.com",
            industry="Aerospace / Defense / Motion Control",
            size="enterprise",
            location="East Aurora, NY",
            is_target=True,
            notes="Applied for engineering/product roles.",
        )

        tycho = Company(
            name="Tycho.AI",
            domain="tycho.ai",
            industry="AgTech / Drones / Autonomy",
            size="startup",
            location="South Bend, IN",
            is_target=False,
            notes="ESTEEM capstone sponsor. CEO: Thom Kenney. Working on Voyager autonomy kit GTM.",
        )

        companies = [zendesk, airbnb, astranis, zema, hashicorp, endor_labs,
                      bloomreach, plug_and_play, whirlpool, moog, tycho]
        db.add_all(companies)
        await db.flush()

        # ═══════════════════════════════════════════════════════════════
        # CONTACTS
        # ═══════════════════════════════════════════════════════════════

        contacts_data = [
            # Silicon Valley Trip
            Contact(
                first_name="Mimy", last_name="(Zendesk)",
                title="Office of the President",
                company_id=zendesk.id,
                source=ContactSource.COMPANY_VISIT,
                source_detail="Silicon Valley Spring Break trip — Zendesk office visit",
                warmth=ContactWarmth.WARM,
                relationship_strength=RelationshipStrength.LIGHT,
                how_we_met="Met at Zendesk office visit during ESTEEM Silicon Valley trip",
                can_help_with="Internal referral at Zendesk, insight into company culture",
                last_interaction_at=now - timedelta(days=6),
                next_follow_up=now + timedelta(days=1),
                follow_up_notes="Send follow-up email. Mention specific conversation topic. Position for APM roles.",
                tags=["sv_trip", "hiring_contact", "follow_up_priority"],
            ),

            # Speaker Panel Contacts
            Contact(
                first_name="Steve", last_name="Broad",
                title="VP Product Management",
                company_id=zema.id,
                source=ContactSource.CONFERENCE,
                source_detail="Speaker panel at Plug & Play — Zema Global, HashiCorp, Endor Labs, Bloomreach execs",
                warmth=ContactWarmth.WARM,
                relationship_strength=RelationshipStrength.LIGHT,
                how_we_met="Speaker panel featuring Zema Global, HashiCorp, Endor Labs, Plug & Play, Bloomreach executives",
                what_we_discussed="Product management career paths, transition from engineering to PM",
                can_help_with="Mentorship, PM career advice, potential role at Zema Global",
                last_interaction_at=now - timedelta(days=5),
                next_follow_up=now + timedelta(days=2),
                follow_up_notes="Mentorship outreach — express interest in learning from his PM journey. Keep it personal, not transactional.",
                tags=["mentor", "pm_leader", "speaker_panel", "high_priority"],
            ),

            # ESTEEM / Notre Dame
            Contact(
                first_name="Thom", last_name="Kenney",
                title="CEO",
                company_id=tycho.id,
                source=ContactSource.ESTEEM,
                source_detail="ESTEEM capstone project sponsor",
                warmth=ContactWarmth.HOT,
                relationship_strength=RelationshipStrength.STRONG,
                how_we_met="Capstone project sponsor at Tycho.AI",
                what_we_discussed="Voyager autonomy kit GTM, Halley VTOL, agricultural drone market",
                can_help_with="Reference letter, startup network connections",
                i_can_help_with="GTM strategy, financial modeling, customer discovery",
                last_interaction_at=now - timedelta(days=2),
                tags=["capstone", "reference", "startup"],
            ),
            Contact(
                first_name="Nicole", last_name="Fittante",
                title="ESTEEM Connection",
                company_id=whirlpool.id,
                source=ContactSource.ESTEEM,
                source_detail="Connected through ESTEEM network",
                warmth=ContactWarmth.WARM,
                relationship_strength=RelationshipStrength.MODERATE,
                how_we_met="ESTEEM network connection — bridge to Whirlpool",
                can_help_with="Internal referral at Whirlpool",
                last_interaction_at=now - timedelta(days=10),
                next_follow_up=now + timedelta(days=3),
                follow_up_notes="Check on Whirlpool application status. Thank for the connection.",
                tags=["whirlpool", "referral"],
            ),
            Contact(
                first_name="Ellen", last_name="Dutton",
                title="Professor",
                source=ContactSource.ESTEEM,
                source_detail="ESTEEM program professor",
                warmth=ContactWarmth.WARM,
                relationship_strength=RelationshipStrength.MODERATE,
                how_we_met="ESTEEM professor",
                can_help_with="Academic reference, Whirlpool connection",
                last_interaction_at=now - timedelta(days=14),
                tags=["professor", "reference", "whirlpool"],
            ),
            Contact(
                first_name="Luke", last_name="Fletcher",
                title="Product Manager",
                company_id=tycho.id,
                source=ContactSource.ESTEEM,
                source_detail="Tycho.AI product manager — capstone collaborator",
                warmth=ContactWarmth.HOT,
                relationship_strength=RelationshipStrength.STRONG,
                how_we_met="Capstone project PM at Tycho.AI",
                what_we_discussed="Voyager pricing validation, Halley deprioritization as primary revenue driver",
                can_help_with="PM career advice, product management reference",
                last_interaction_at=now - timedelta(days=3),
                tags=["capstone", "pm", "reference"],
            ),

            # ESTEEM Teammates
            Contact(
                first_name="Adam", last_name="Andres",
                source=ContactSource.ESTEEM,
                source_detail="First Signal co-founder — ESTEEM teammate",
                warmth=ContactWarmth.HOT,
                relationship_strength=RelationshipStrength.STRONG,
                how_we_met="ESTEEM classmate, First Signal project teammate",
                what_we_discussed="First Signal AI skills platform, pitch deck iterations",
                tags=["esteem", "first_signal", "teammate"],
                last_interaction_at=now - timedelta(days=1),
            ),
            Contact(
                first_name="Ellie", last_name="Kissane",
                source=ContactSource.ESTEEM,
                source_detail="First Signal co-founder — ESTEEM teammate",
                warmth=ContactWarmth.HOT,
                relationship_strength=RelationshipStrength.STRONG,
                how_we_met="ESTEEM classmate, First Signal project teammate",
                tags=["esteem", "first_signal", "teammate"],
                last_interaction_at=now - timedelta(days=1),
            ),
            Contact(
                first_name="Owen", last_name="Volk",
                source=ContactSource.ESTEEM,
                source_detail="First Signal co-founder — ESTEEM teammate",
                warmth=ContactWarmth.HOT,
                relationship_strength=RelationshipStrength.STRONG,
                how_we_met="ESTEEM classmate, First Signal project teammate",
                tags=["esteem", "first_signal", "teammate"],
                last_interaction_at=now - timedelta(days=1),
            ),
        ]

        db.add_all(contacts_data)
        await db.flush()

        # ═══════════════════════════════════════════════════════════════
        # INTERACTIONS (sample history)
        # ═══════════════════════════════════════════════════════════════

        interactions = [
            Interaction(
                contact_id=contacts_data[0].id,  # Mimy
                interaction_type=InteractionType.IN_PERSON,
                date=now - timedelta(days=6),
                subject="Zendesk office visit",
                notes="Met during ESTEEM Silicon Valley trip. Toured the office, discussed company culture and product org structure.",
                outcome="She suggested looking at open APM/PM roles and applying through the portal.",
                direction="inbound",
            ),
            Interaction(
                contact_id=contacts_data[1].id,  # Steve Broad
                interaction_type=InteractionType.EVENT,
                date=now - timedelta(days=5),
                subject="Speaker panel at Plug & Play",
                notes="Steve spoke on product management leadership and career transitions from engineering. Very approachable after the panel.",
                outcome="Brief conversation after — he's open to mentoring. Need to send formal outreach.",
                direction="inbound",
            ),
            Interaction(
                contact_id=contacts_data[2].id,  # Thom Kenney
                interaction_type=InteractionType.VIDEO_CALL,
                date=now - timedelta(days=2),
                subject="Capstone progress update",
                notes="Presented updated financial model with NPV/IRR analysis. Discussed Adam (4,000-acre co-dev partner) progress.",
                outcome="Thom approved the GTM strategy direction. Oral exam prep next.",
                direction="outbound",
            ),
        ]
        db.add_all(interactions)

        # ═══════════════════════════════════════════════════════════════
        # SAMPLE JOBS (manually entered — scraper will add more)
        # ═══════════════════════════════════════════════════════════════

        jobs = [
            Job(
                title="Associate Product Manager",
                company_id=zendesk.id,
                url="https://www.zendesk.com/jobs/",
                location="San Francisco, CA",
                source="manual",
                status=JobStatus.INTERESTED,
                has_warm_contact=True,
                matched_contact_ids=[contacts_data[0].id],
                posted_at=now - timedelta(days=3),
                tags=["apm", "entry_level"],
                notes="Mimy from office visit could be a warm intro.",
            ),
            Job(
                title="NPI Engineer — Hardware Products",
                company_id=whirlpool.id,
                location="Benton Harbor, MI",
                source="manual",
                status=JobStatus.APPLIED,
                applied_at=now - timedelta(days=8),
                has_warm_contact=True,
                matched_contact_ids=[contacts_data[3].id],
                posted_at=now - timedelta(days=15),
                tags=["npi", "hardware"],
                notes="Applied via Nicole Fittante's referral. Connected through Prof. Dutton.",
            ),
            Job(
                title="Product Development Engineer",
                company_id=astranis.id,
                location="San Francisco, CA",
                source="manual",
                status=JobStatus.NEW,
                posted_at=now - timedelta(days=2),
                tags=["hardware", "product_engineer"],
                notes="Visited office during SV trip. Satellite hardware — great mechatronics fit.",
            ),
        ]
        db.add_all(jobs)

        # ═══════════════════════════════════════════════════════════════
        # MY PROFILE
        # ═══════════════════════════════════════════════════════════════

        profile = Profile(
            full_name="Moises Alejandro Carrera Alcacio",
            email="mcarrera@nd.edu",
            linkedin_url="https://www.linkedin.com/in/moisescarrera/",
            headline="Mechatronics Engineer | MS ESTEEM @ Notre Dame | Product & GTM Strategy",
            summary=(
                "Mechatronics engineer with hands-on experience in hardware product development, "
                "artificial vision, PCB design, and UX research. Currently completing my Master's "
                "at Notre Dame's ESTEEM program, bridging engineering, science, and business. "
                "Led GTM strategy and financial modeling for Tycho.AI's agricultural drone platform. "
                "Passionate about bringing hardware products to market."
            ),
            education=[
                {
                    "institution": "University of Notre Dame — ESTEEM Program",
                    "degree": "MS in Engineering, Science, Technology Entrepreneurship",
                    "graduation": "May 2026",
                },
                {
                    "institution": "Universidad Anáhuac Querétaro",
                    "degree": "BEng in Mechatronics Engineering",
                    "exchange": "Florence, Italy",
                },
            ],
            experience=[
                {
                    "company": "Tycho.AI",
                    "role": "ESTEEM Capstone — GTM Strategy & Financial Modeling",
                    "highlights": [
                        "49-50 customer discovery interviews",
                        "5-year Excel financial model with NPV/IRR/unit economics",
                        "Strategic kernel document and beachhead market definition",
                    ],
                },
                {
                    "company": "Mabe TyP",
                    "role": "NTI Intern — Artificial Vision & UX Research",
                    "highlights": [
                        "Artificial vision systems",
                        "PCB design with Altium Designer",
                        "UX research for appliance interfaces",
                    ],
                },
                {
                    "company": "Irish Nostalgia",
                    "role": "Product Growth & E-Commerce Lead",
                    "highlights": [
                        "3D product design in SolidWorks",
                        "Manufacturing on Bambu Lab printers",
                        "Shopify storefront (custom Liquid/CSS)",
                        "Officially licensed by Notre Dame and Fanatics",
                    ],
                },
            ],
            skills=[
                "Product Management", "GTM Strategy", "Financial Modeling",
                "SolidWorks", "PCB Design (Altium)", "Python",
                "3D Printing / Additive Manufacturing", "Customer Discovery",
                "Shopify / E-commerce", "Bilingual (English/Spanish)",
            ],
            target_roles=[
                "Associate Product Manager",
                "NPI Engineer",
                "Product Development Engineer",
                "Business Analyst",
                "Technical Program Manager",
            ],
            target_industries=[
                "AgTech", "Hardware", "AI/ML", "SaaS",
                "Aerospace", "Consumer Electronics", "Drones",
            ],
            target_locations=[
                "San Francisco Bay Area", "Chicago", "Remote",
                "New York", "Austin", "Seattle",
            ],
            fun_facts=[
                "Training for a half marathon",
                "Built an officially licensed Notre Dame merchandise brand",
                "Studied abroad in Florence, Italy",
                "3D prints products on a Bambu Lab X1C",
            ],
        )
        db.add(profile)

        await db.commit()

        print("✅ Seed data loaded!")
        print(f"   {len(companies)} companies")
        print(f"   {len(contacts_data)} contacts")
        print(f"   {len(interactions)} interactions")
        print(f"   {len(jobs)} jobs")
        print(f"   1 profile (Moy)")
        print()
        print("🚀 Open http://localhost:8000/docs to explore the API")


if __name__ == "__main__":
    asyncio.run(seed())
