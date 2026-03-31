# ============================================================
#  yeseeeooo — Brand Intelligence Crawler
#  File: crawler.py
#  What it does: visits a client's website URL and extracts
#  brand data — keywords, colors, tone, and more.
#  Run: python crawler.py
# ============================================================

import requests
from bs4 import BeautifulSoup
from collections import Counter
import re
import json

# ── Stop words to ignore when counting keywords ─────────────
STOP_WORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to",
    "for", "of", "with", "is", "it", "this", "that", "we", "our",
    "your", "you", "are", "be", "by", "from", "as", "more", "get",
    "all", "can", "has", "have", "do", "not", "was", "they", "their",
    "will", "about", "us", "my", "its", "he", "she", "which", "how"
}


# ── 1. FETCH the website HTML ────────────────────────────────
def fetch_page(url):
    """
    Visit the URL and download the page HTML.
    Returns the HTML text, or None if it fails.
    """
    print(f"\n🌐 Visiting: {url}")
    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
            )
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        print("✅ Page fetched successfully!")
        return response.text
    except Exception as e:
        print(f"❌ Could not fetch page: {e}")
        return None


# ── 2. EXTRACT brand name ────────────────────────────────────
def extract_brand_name(soup, url):
    """
    Try to find the business name from the page title or OG tags.
    """
    # Try Open Graph site name first (most accurate)
    og_name = soup.find("meta", property="og:site_name")
    if og_name and og_name.get("content"):
        return og_name["content"].strip()

    # Try the page <title> tag
    title_tag = soup.find("title")
    if title_tag:
        title = title_tag.get_text()
        # Remove common suffixes like "| Home" or "- Official Site"
        title = re.split(r"[|\-–]", title)[0].strip()
        if title:
            return title

    # Fall back to the domain name
    domain = url.replace("https://", "").replace("http://", "").split("/")[0]
    return domain.replace("www.", "").split(".")[0].title()


# ── 3. EXTRACT meta description ──────────────────────────────
def extract_description(soup):
    """
    Get the meta description — often summarises what the business does.
    """
    meta_desc = soup.find("meta", attrs={"name": "description"})
    if meta_desc and meta_desc.get("content"):
        return meta_desc["content"].strip()

    og_desc = soup.find("meta", property="og:description")
    if og_desc and og_desc.get("content"):
        return og_desc["content"].strip()

    return "No description found."


# ── 4. EXTRACT top keywords ──────────────────────────────────
def extract_keywords(soup):
    """
    Collect all visible text, count the most repeated words.
    Ignores stop words and short words (less than 4 letters).
    Returns the top 10 keywords.
    """
    # Grab text from important tags only
    text_tags = soup.find_all(["h1", "h2", "h3", "p", "li", "span", "a"])
    all_text = " ".join(tag.get_text() for tag in text_tags)

    # Clean: lowercase, remove punctuation, split into words
    words = re.findall(r'\b[a-zA-Z]{4,}\b', all_text.lower())

    # Remove stop words
    filtered = [w for w in words if w not in STOP_WORDS]

    # Count and return top 10
    counter = Counter(filtered)
    top_keywords = [word for word, count in counter.most_common(10)]
    return top_keywords


# ── 5. EXTRACT headings ──────────────────────────────────────
def extract_headings(soup):
    """
    Pull all H1 and H2 headings — they reveal what the business
    thinks is most important.
    """
    headings = []
    for tag in soup.find_all(["h1", "h2"]):
        text = tag.get_text(strip=True)
        if text and len(text) > 3:
            headings.append(text)
    return headings[:8]  # Return max 8 headings


# ── 6. EXTRACT social media links ────────────────────────────
def extract_social_links(soup):
    """
    Find links to social media platforms in the page.
    """
    platforms = {
        "twitter": "Twitter/X",
        "linkedin": "LinkedIn",
        "facebook": "Facebook",
        "instagram": "Instagram",
        "youtube": "YouTube",
        "reddit": "Reddit",
    }
    found = {}
    for a_tag in soup.find_all("a", href=True):
        href = a_tag["href"].lower()
        for key, label in platforms.items():
            if key in href and label not in found:
                found[label] = a_tag["href"]
    return found


# ── 7. EXTRACT CSS colors ────────────────────────────────────
def extract_colors(html_text):
    """
    Search the raw HTML/CSS for hex color codes like #FF5733.
    These hint at the brand's color palette.
    """
    hex_colors = re.findall(r'#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b', html_text)

    # Count and return the most common colors (skip near-black/white)
    filtered = []
    for color in hex_colors:
        c = color.lower()
        if c not in {"#ffffff", "#fff", "#000000", "#000", "#333333", "#333"}:
            filtered.append(c)

    counter = Counter(filtered)
    top_colors = [color for color, _ in counter.most_common(5)]
    return top_colors


# ── 8. DETECT tone ───────────────────────────────────────────
def detect_tone(soup):
    """
    Simple tone detection based on word patterns in the page text.
    """
    text = soup.get_text().lower()

    tone_signals = {
        "professional": ["enterprise", "solution", "strategy", "expertise", "professional", "trusted", "clients"],
        "playful":      ["fun", "awesome", "amazing", "love", "easy", "simple", "cool", "wow"],
        "technical":    ["api", "developer", "integrate", "platform", "stack", "cloud", "data", "ai"],
        "friendly":     ["hello", "welcome", "together", "community", "people", "team", "join"],
        "urgent":       ["now", "today", "limited", "offer", "deal", "free", "save", "discount"],
    }

    scores = {}
    for tone, keywords in tone_signals.items():
        scores[tone] = sum(text.count(kw) for kw in keywords)

    # Return the tone with the highest score
    detected = max(scores, key=scores.get)
    return detected if scores[detected] > 0 else "neutral"


# ── 9. MAIN CRAWLER FUNCTION ─────────────────────────────────
def crawl_brand(url):
    """
    Main function — runs all the extraction steps and
    returns a brand profile dictionary.
    """
    # Make sure URL has https://
    if not url.startswith("http"):
        url = "https://" + url

    # Step 1: Fetch the page
    html = fetch_page(url)
    if not html:
        return None

    # Step 2: Parse the HTML
    soup = BeautifulSoup(html, "html.parser")

    print("🔍 Analysing brand data...")

    # Step 3: Run all extractors
    brand_name  = extract_brand_name(soup, url)
    description = extract_description(soup)
    keywords    = extract_keywords(soup)
    headings    = extract_headings(soup)
    social      = extract_social_links(soup)
    colors      = extract_colors(html)
    tone        = detect_tone(soup)

    # Step 4: Package into a brand profile
    brand_profile = {
        "url":         url,
        "brand_name":  brand_name,
        "description": description,
        "tone":        tone,
        "top_keywords": keywords,
        "headings":    headings,
        "colors_found": colors,
        "social_links": social,
    }

    return brand_profile


# ── 10. PRINT RESULTS NICELY ─────────────────────────────────
def print_report(profile):
    """
    Display the brand profile in a readable format.
    """
    print("\n" + "=" * 55)
    print("  📊  BRAND INTELLIGENCE REPORT — yeseeeooo")
    print("=" * 55)
    print(f"  Brand Name  : {profile['brand_name']}")
    print(f"  URL         : {profile['url']}")
    print(f"  Tone        : {profile['tone'].upper()}")
    print(f"\n  Description :")
    print(f"  {profile['description'][:200]}")
    print(f"\n  Top Keywords:")
    print(f"  {', '.join(profile['top_keywords'])}")
    print(f"\n  Page Headings Found:")
    for h in profile["headings"]:
        print(f"    • {h}")
    print(f"\n  Colors in CSS:")
    print(f"  {', '.join(profile['colors_found']) if profile['colors_found'] else 'None found'}")
    print(f"\n  Social Media:")
    if profile["social_links"]:
        for platform, link in profile["social_links"].items():
            print(f"    • {platform}: {link}")
    else:
        print("    None found")
    print("=" * 55)


# ── RUN IT ───────────────────────────────────────────────────
if __name__ == "__main__":
    # 👇 Change this to your client's website URL
    test_url = input("\nEnter the client website URL to crawl:").strip()

    profile = crawl_brand(test_url)

    if profile:
        print_report(profile)

        # Save output to a JSON file
        with open("brand_profile.json", "w") as f:
            json.dump(profile, f, indent=2)
        print("\n💾 Saved to brand_profile.json")
    else:
        print("\n❌ Crawl failed. Check the URL and try again.")