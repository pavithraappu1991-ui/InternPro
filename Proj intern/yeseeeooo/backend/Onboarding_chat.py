# ============================================================
#  yeseeeooo — Onboarding Chatbot
#  File: backend/onboarding_chat.py
#  Questions match exactly the yeseeeooo product doc v2.0
#  Run: python onboarding_chat.py
# ============================================================

import time
import json
import os
from crawler import crawl_brand

# ── Helper: typing effect so it feels like a real chat ───────
def typewrite(text, delay=0.03):
    for char in text:
        print(char, end="", flush=True)
        time.sleep(delay)
    print()

def space():
    print()

def bot(message):
    space()
    typewrite(f"  🤖  {message}")
    space()

def ask(prompt):
    return input(f"  👤  {prompt}\n  ➤  ").strip()

def divider():
    print("  " + "─" * 50)

# ── Print the brand report nicely ────────────────────────────
def show_brand_report(profile, client_name):
    space()
    divider()
    space()
    typewrite(f"  ✨  Brand Intelligence Report for {client_name}")
    space()
    divider()
    space()
    typewrite(f"  Brand Name   :  {profile.get('brand_name', 'N/A')}")
    typewrite(f"  Website      :  {profile.get('url', 'N/A')}")
    typewrite(f"  Tone         :  {profile.get('tone', 'N/A').upper()}")
    space()
    desc = profile.get('description', 'N/A')
    typewrite(f"  Description  :")
    typewrite(f"  {desc[:180]}{'...' if len(desc) > 180 else ''}")
    space()
    keywords = profile.get('top_keywords', [])
    typewrite(f"  Top Keywords :  {', '.join(keywords[:7])}")
    space()
    colors = profile.get('colors_found', [])
    if colors:
        typewrite(f"  Brand Colors :  {', '.join(colors[:4])}")
    space()
    social = profile.get('social_links', {})
    if social:
        typewrite("  Social Media :")
        for platform, link in list(social.items())[:3]:
            typewrite(f"    • {platform}: {link}")
    space()
    headings = profile.get('headings', [])
    if headings:
        typewrite("  Page Headings Found:")
        for h in headings[:4]:
            typewrite(f"    • {h}")
    space()
    divider()

# ── Save the full onboarding data ────────────────────────────
def save_onboarding(data):
    os.makedirs("../outputs", exist_ok=True)
    path = "../outputs/onboarding_data.json"
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    typewrite(f"  💾  Saved to outputs/onboarding_data.json")

# ── MAIN CHATBOT ──────────────────────────────────────────────
def run_chatbot():

    # ── Welcome ───────────────────────────────────────────────
    space()
    divider()
    space()
    typewrite("        Welcome to  y e s e e e o o o  ✨")
    typewrite("     Your business, everywhere the internet looks.")
    space()
    divider()

    bot("Hi there! I'm your yeseeeooo onboarding assistant.")
    bot("I'll ask you 7 quick questions to set up your")
    bot("personalised AI marketing team. Let's go! 🚀")

    onboarding = {}

    # ── Q1: Business name ─────────────────────────────────────
    # Used as the brand identity anchor for all agent content
    divider()
    bot("Question 1 of 7")
    bot("What is your business name?")
    bot("(This will be used as the brand identity anchor")
    bot("for all of your agent content.)")
    business_name = ask("Your business name")
    while not business_name:
        bot("Please enter your business name to continue.")
        business_name = ask("Your business name")
    onboarding["business_name"] = business_name
    bot(f"Great — {business_name} it is! 💪")

    # ── Q2: What the business does ────────────────────────────
    # Seeds the Writer Agents' understanding of the brand voice
    divider()
    bot("Question 2 of 7")
    bot(f"What does {business_name} do?")
    bot("(Write 2-3 sentences — this seeds your Writer Agents'")
    bot("understanding of your brand voice.)")
    description = ask("What your business does")
    while not description:
        bot("No worries, take your time! What does your business do?")
        description = ask("What your business does")
    onboarding["description"] = description
    bot("Perfect — that gives your agents a strong brand voice to work with.")

    # ── Q3: Website URL ───────────────────────────────────────
    # Triggers the Brand Intelligence crawler (Phase 1 tech)
    divider()
    bot("Question 3 of 7")
    bot("What is your website URL?")
    bot("(e.g. https://yourbusiness.com)")
    bot("This triggers your Brand Intelligence crawler")
    bot("to automatically scan and learn your brand.)")
    url = ask("Your website URL")
    while not url:
        bot("A website URL is needed to run your brand crawl!")
        url = ask("Your website URL")

    if not url.startswith("http"):
        url = "https://" + url
    onboarding["url"] = url

    bot(f"Got it! Scanning {url} now...")
    bot("Your Brand Intelligence crawler is running... 🔍")

    # Run the crawler
    profile = crawl_brand(url)

    if profile:
        bot("Crawl complete! Your brand data has been extracted. ✅")
    else:
        bot("Hmm, I had trouble reading that URL.")
        bot("Continuing with the info you've given me.")
        profile = {"url": url, "brand_name": business_name}

    # ── Q4: Competitors ───────────────────────────────────────
    # Pre-seeds the competitor tracking module
    divider()
    bot("Question 4 of 7")
    bot("Who are your main competitors? (optional)")
    bot("(Press Enter to skip.)")
    bot("This pre-seeds your competitor tracking module so")
    bot("your agents can monitor and outperform them.)")
    competitors = ask("Your competitors (comma separated, or press Enter to skip)")
    onboarding["competitors"] = competitors if competitors else "Not specified"
    if competitors:
        bot(f"Got it — I'll track {competitors.split(',')[0].strip()} and others for you.")
    else:
        bot("No problem — we can add competitors later!")

    # ── Q5: Target audience ───────────────────────────────────
    # Guides tone, platform selection, and community targeting
    divider()
    bot("Question 5 of 7")
    bot("What is your target audience?")
    bot("(e.g. small business owners, college students,")
    bot("working professionals, young parents...)")
    bot("This guides your agents' tone, platform selection,")
    bot("and community targeting.)")
    audience = ask("Your target audience")
    while not audience:
        bot("Who are the people you most want to reach?")
        audience = ask("Your target audience")
    onboarding["target_audience"] = audience
    bot(f"Perfect — your agents will speak directly to {audience}.")

    # ── Q6: Platforms ─────────────────────────────────────────
    # Prioritises agent deployment
    divider()
    bot("Question 6 of 7")
    bot("Which platforms matter most to you?")
    bot("Options: Reddit, LinkedIn, Medium, Quora,")
    bot("         Instagram, Twitter/X, Facebook")
    bot("(Pick as many as you like, separated by commas.)")
    bot("This prioritises where your agents get deployed.)")
    platforms = ask("Your preferred platforms")
    while not platforms:
        bot("Where do you want your brand to show up?")
        platforms = ask("Your preferred platforms")
    onboarding["platforms"] = platforms
    bot(f"Great — your agents will focus on {platforms}.")

    # ── Q7: Primary goal ──────────────────────────────────────
    # More website traffic, brand awareness, lead generation
    divider()
    bot("Question 7 of 7 — last one!")
    bot("What is your primary goal?")
    bot("  1.  More website traffic")
    bot("  2.  Brand awareness")
    bot("  3.  Lead generation")
    bot("  4.  Something else — just type it!")
    goal = ask("Your primary goal (type 1, 2, 3 or describe)")
    goal_map = {
        "1": "More website traffic",
        "2": "Brand awareness",
        "3": "Lead generation"
    }
    onboarding["primary_goal"] = goal_map.get(goal, goal)
    bot(f"Excellent! Everything your agents do will be")
    bot(f"optimised for: {onboarding['primary_goal']} 🎯")

    # ── Loading animation ─────────────────────────────────────
    divider()
    bot("That's all 7 questions done! 🎉")
    bot("Setting up your personalised agent team now...")
    time.sleep(0.5)
    typewrite("  ⏳  Analysing your brand data...", delay=0.04)
    time.sleep(0.6)
    typewrite("  ⏳  Building your brand intelligence profile...", delay=0.04)
    time.sleep(0.6)
    typewrite("  ⏳  Assembling your agent team...", delay=0.04)
    time.sleep(0.8)

    # ── Show brand report ─────────────────────────────────────
    if profile:
        show_brand_report(profile, business_name)

    # ── Save everything ───────────────────────────────────────
    onboarding["brand_profile"] = profile
    save_onboarding(onboarding)

    # ── Agent team reveal ─────────────────────────────────────
    space()
    divider()
    space()
    typewrite(f"  🎉  Your agent team is ready, {business_name}!")
    space()
    typewrite("  👩  Maya  — Lead Writer & Brand Voice")
    typewrite("  👨  Sam   — Blog & SEO Content Specialist")
    typewrite("  👩  Zoe   — Social Media Copy Agent")
    typewrite("  👨  Leo   — Community & Reddit Agent")
    typewrite("  👩  Aria  — GEO & AI Engine Optimisation")
    typewrite("  👨  Finn  — Outreach & Link Building")
    typewrite("  👩  Nova  — Analytics & Insights")
    space()
    bot(f"Your team is already learning about {business_name}.")
    bot(f"Goal     : {onboarding['primary_goal']}")
    bot(f"Platforms: {onboarding['platforms']}")
    bot(f"Audience : {onboarding['target_audience']}")
    space()
    bot("Welcome to yeseeeooo — let's build something remarkable. ✨")
    space()
    divider()
    space()


# ── RUN ───────────────────────────────────────────────────────
if __name__ == "__main__":
    run_chatbot()