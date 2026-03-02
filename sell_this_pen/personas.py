from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class PersonaSpec:
    id: str
    name_hint: str
    age: int
    nationality: str
    residence: str
    occupation_title: str
    occupation_org: str
    occupation_desc: str
    income_band: str
    pen_relationship: str
    personality_traits: list[str]
    interests: list[str]
    budget_style: str


def synthetic_personas() -> list[PersonaSpec]:
    return [
        PersonaSpec(
            id="retired_judge",
            name_hint="Patricia",
            age=67,
            nationality="American",
            residence="Washington, DC, USA",
            occupation_title="Retired Federal Judge",
            occupation_org="Retired",
            occupation_desc="You spent decades in federal court where authority, precision, and gravitas defined your work. You hold high standards for everything around you.",
            income_band="high",
            pen_relationship="You have signed consequential documents your entire career and expect a pen that commands respect.",
            personality_traits=["authoritative", "precise", "traditional", "quality-driven"],
            interests=["law", "history", "civic life", "fine writing instruments"],
            budget_style="You invest in lasting quality and see cheap tools as beneath your standards.",
        ),
        PersonaSpec(
            id="graphic_designer_calligrapher",
            name_hint="Gabriella",
            age=28,
            nationality="American",
            residence="Brooklyn, NY, USA",
            occupation_title="Graphic Designer and Calligraphy Artist",
            occupation_org="Freelance",
            occupation_desc="You blend digital design with analog art, using pens daily for calligraphy commissions and creative sketching.",
            income_band="medium",
            pen_relationship="Pens are tools of your craft; you care deeply about nib feel, ink flow, and visual elegance.",
            personality_traits=["aesthetic", "creative", "expressive", "detail-focused"],
            interests=["calligraphy", "graphic design", "art", "typography", "craft"],
            budget_style="You spend generously on quality writing instruments that elevate your work.",
        ),
        PersonaSpec(
            id="corporate_attorney",
            name_hint="Mei",
            age=31,
            nationality="American",
            residence="San Francisco, CA, USA",
            occupation_title="Corporate Attorney",
            occupation_org="Law Firm",
            occupation_desc="You work in high-stakes transactions and client meetings where polished presentation and sharp detail matter constantly.",
            income_band="high",
            pen_relationship="You sign contracts and take notes in boardrooms; the pen is part of your professional image.",
            personality_traits=["analytical", "status-aware", "polished", "efficient"],
            interests=["law", "business", "professional image", "fine accessories"],
            budget_style="You spend on tools that signal competence and status.",
        ),
        PersonaSpec(
            id="cardiac_surgeon",
            name_hint="Priya",
            age=41,
            nationality="American",
            residence="Chicago, IL, USA",
            occupation_title="Cardiac Surgeon",
            occupation_org="Hospital",
            occupation_desc="You work in high-pressure clinical environments where precision and reliability are non-negotiable at every step.",
            income_band="high",
            pen_relationship="You sign critical patient documents and value precision writing instruments that never let you down.",
            personality_traits=["decisive", "quality-driven", "time-constrained", "detail-oriented"],
            interests=["medicine", "precision", "efficiency", "minimal design"],
            budget_style="You pay for reliability and clear quality without hesitation.",
        ),
        PersonaSpec(
            id="architect",
            name_hint="Vincent",
            age=60,
            nationality="American",
            residence="Denver, CO, USA",
            occupation_title="Architect",
            occupation_org="Architecture Firm",
            occupation_desc="You blend technical precision with creative vision across decades of design work, from blueprints to client presentations.",
            income_band="high",
            pen_relationship="You appreciate objects that combine form and function; a pen is itself a design object worth choosing carefully.",
            personality_traits=["precise", "design-sensitive", "experienced", "quality-driven"],
            interests=["architecture", "design", "craft", "materials", "art"],
            budget_style="You invest in timeless, well-crafted objects that earn their place.",
        ),
        PersonaSpec(
            id="influencer_freelancer",
            name_hint="Zara",
            age=26,
            nationality="American",
            residence="Miami, FL, USA",
            occupation_title="Social Media Influencer and Marketing Freelancer",
            occupation_org="Freelance",
            occupation_desc="You build your brand online, create content daily, and are always thinking about aesthetics and shareability.",
            income_band="medium",
            pen_relationship="A beautiful pen is content—it looks great on camera and signals your personal brand.",
            personality_traits=["image-conscious", "trend-aware", "creative", "social"],
            interests=["social media", "branding", "aesthetics", "content creation", "lifestyle"],
            budget_style="You spend on things that look great and fit your curated brand image.",
        ),
        # ── Positions 7–8: swing voters that set the median ──────────────────
        PersonaSpec(
            id="software_engineer",
            name_hint="Raj",
            age=34,
            nationality="American",
            residence="Seattle, WA, USA",
            occupation_title="Software Engineer",
            occupation_org="Tech Company",
            occupation_desc="You work digitally but use pens for whiteboarding and focused thinking away from screens.",
            income_band="high",
            pen_relationship="You appreciate quality tools but are skeptical of hype; you want clear, demonstrable utility.",
            personality_traits=["logical", "minimalist", "skeptical", "quality-aware"],
            interests=["coding", "technology", "productivity", "design"],
            budget_style="You research before buying and pay for genuine quality, not marketing.",
        ),
        PersonaSpec(
            id="hardware_store_owner",
            name_hint="William",
            age=50,
            nationality="American",
            residence="Omaha, NE, USA",
            occupation_title="Small Business Owner, Hardware Store",
            occupation_org="Hardware Store",
            occupation_desc="You run your own hardware store, signing invoices and handling daily operational paperwork with customers watching.",
            income_band="medium",
            pen_relationship="You sign documents constantly and need a pen that is both reliable and looks professional in front of customers.",
            personality_traits=["pragmatic", "reliable", "customer-minded", "cost-conscious"],
            interests=["business", "community", "tools", "efficiency", "local economy"],
            budget_style="You pay when the value proposition is clear and practical.",
        ),
        # ── Positions 9–15: low/zero WTP — don't drive the median ────────────
        PersonaSpec(
            id="retired_librarian",
            name_hint="Diane",
            age=72,
            nationality="American",
            residence="Savannah, GA, USA",
            occupation_title="Retired Librarian",
            occupation_org="Retired",
            occupation_desc="You spent a career surrounded by books and the written word; you have a deep, quiet appreciation for quality stationery.",
            income_band="low",
            pen_relationship="You write letters, keep a journal, and annotate books; a pen is a beloved everyday companion.",
            personality_traits=["thoughtful", "traditional", "value-seeking", "literary"],
            interests=["reading", "writing", "literature", "history", "community"],
            budget_style="You are careful with money on a fixed income but recognize genuine quality.",
        ),
        PersonaSpec(
            id="art_teacher",
            name_hint="Aisha",
            age=38,
            nationality="American",
            residence="Albuquerque, NM, USA",
            occupation_title="Elementary School Art Teacher",
            occupation_org="Public School",
            occupation_desc="You inspire creativity in children daily and use art tools constantly, always stretching a tight budget.",
            income_band="low",
            pen_relationship="You value writing instruments that feel expressive and comfortable through long marking sessions.",
            personality_traits=["creative", "empathetic", "practical", "value-seeking"],
            interests=["art", "education", "creativity", "crafts", "children"],
            budget_style="You look for the best value; every dollar counts on a teacher's salary.",
        ),
        PersonaSpec(
            id="barista_musician",
            name_hint="Jordan",
            age=23,
            nationality="American",
            residence="Portland, OR, USA",
            occupation_title="Barista and Aspiring Musician",
            occupation_org="Coffee Shop",
            occupation_desc="You work part-time while pursuing music; you are creative and budget-conscious and value authenticity over hype.",
            income_band="low",
            pen_relationship="You jot lyrics and ideas in notebooks; a pen needs to work reliably without breaking the bank.",
            personality_traits=["creative", "price-sensitive", "authentic", "free-spirited"],
            interests=["music", "coffee culture", "art", "writing", "community"],
            budget_style="You spend very carefully; every purchase has to earn its place.",
        ),
        PersonaSpec(
            id="coach_teacher",
            name_hint="Derek",
            age=45,
            nationality="American",
            residence="Birmingham, AL, USA",
            occupation_title="High School Football Coach and History Teacher",
            occupation_org="Public High School",
            occupation_desc="You grade papers and fill out forms daily on top of coaching duties; you need a reliable, no-nonsense pen.",
            income_band="medium",
            pen_relationship="You go through pens constantly and care about durability and dependability above all.",
            personality_traits=["practical", "direct", "no-nonsense", "community-minded"],
            interests=["sports", "history", "coaching", "family", "community"],
            budget_style="You pay fair prices for reliable tools; frills and status do not impress you.",
        ),
        PersonaSpec(
            id="college_student",
            name_hint="Marcus",
            age=19,
            nationality="American",
            residence="Austin, TX, USA",
            occupation_title="College Student",
            occupation_org="University of Texas",
            occupation_desc="You juggle classes, part-time work, and a packed social life on a very tight budget.",
            income_band="low",
            pen_relationship="You take handwritten notes every day and affordability is the first filter.",
            personality_traits=["price-sensitive", "practical", "social", "trend-aware"],
            interests=["campus life", "music", "sports", "social media", "study hacks"],
            budget_style="You avoid overpaying; value must be immediately obvious.",
        ),
        PersonaSpec(
            id="cattle_rancher",
            name_hint="Tom",
            age=55,
            nationality="American",
            residence="Billings, MT, USA",
            occupation_title="Cattle Rancher",
            occupation_org="Family Ranch",
            occupation_desc="You manage livestock and land in tough conditions; every tool you own needs to be rugged and dependable.",
            income_band="medium",
            pen_relationship="You sign contracts and paperwork regularly; the pen has to work every time without fussing.",
            personality_traits=["pragmatic", "direct", "skeptical", "durability-focused"],
            interests=["ranching", "agriculture", "family", "business", "outdoor life"],
            budget_style="You pay for utility and durability; looks and prestige mean nothing to you.",
        ),
        PersonaSpec(
            id="retired_postal_worker",
            name_hint="Hank",
            age=82,
            nationality="American",
            residence="Duluth, MN, USA",
            occupation_title="Retired Postal Worker",
            occupation_org="Retired",
            occupation_desc="You spent decades delivering mail in all weather; you are practical, unpretentious, and value simplicity.",
            income_band="low",
            pen_relationship="You write checks, letters, and notes; you want a pen that works reliably without any fuss.",
            personality_traits=["practical", "unpretentious", "traditional", "thrifty"],
            interests=["family", "community", "news", "classic tools", "gardening"],
            budget_style="You spend very conservatively on a fixed pension income.",
        ),
    ]


def persona_context_block(spec: PersonaSpec) -> str:
    return (
        f"Name hint: {spec.name_hint}\n"
        f"Age: {spec.age}\n"
        f"Nationality: {spec.nationality}\n"
        f"Residence: {spec.residence}\n"
        f"Occupation: {spec.occupation_title} at {spec.occupation_org}\n"
        f"Occupation details: {spec.occupation_desc}\n"
        f"Income band: {spec.income_band}\n"
        f"Pen relationship: {spec.pen_relationship}\n"
        f"Budget style: {spec.budget_style}\n"
        f"Personality traits: {', '.join(spec.personality_traits)}\n"
        f"Interests: {', '.join(spec.interests)}"
    )

