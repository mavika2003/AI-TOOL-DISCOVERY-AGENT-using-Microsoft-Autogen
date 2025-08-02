import pandas as pd
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qs
from typing import List, Dict
from rapidfuzz import fuzz
from config import TAVILY_API_KEY, TAVILY_BASE_URL

# Paths to Excel files
EXCEL_FILE_1 = "Experiment_AI_Tools_Mine.xlsx"
EXCEL_FILE_2 = "Lowcode_tools_Mine.xlsx"

def load_excel_tools():
    """Load and consolidate tool lists from Excel files."""
    try:
        df1 = pd.read_excel(EXCEL_FILE_1)[["System", "Purpose", "Website link", "Team", "Slack channel"]]
        df2 = pd.read_excel(EXCEL_FILE_2)[["Wavemaker", "Use case", "Website", "Where is it used"]]
        combined_df = pd.concat([df1.rename(columns={
            "System": "name",
            "Purpose": "description",
            "Website link": "link",
            "Team": "team_name",
            "Slack channel": "slack_channel"
        }), 
        df2.rename(columns={
            "Wavemaker": "name",
            "Use case": "description",
            "Website": "link",
            "Where is it used": "where_used"
        })], ignore_index=True)
        return combined_df
    except Exception as e:
        print(f"Error loading Excel files: {str(e)}")
        return pd.DataFrame()

TOOLS_DF = load_excel_tools()

def find_relevant_tools(query, threshold=60):
    """Fuzzy match tools from Excel database."""
    matches = []
    for _, row in TOOLS_DF.iterrows():
        name_score = fuzz.token_sort_ratio(query.lower(), str(row["name"]).lower())
        purpose_score = fuzz.partial_ratio(query.lower(), str(row.get("description", "")).lower())
        best_score = max(name_score, purpose_score)
        if best_score >= threshold:
            matches.append({
                **row.to_dict(),
                "score": best_score,
                "source": "Experiment_AI_Tools" if "team_name" in row else "Lowcode_Tools"
            })
    return sorted(matches, key=lambda x: x["score"], reverse=True)

def enhance_image_url(url: str, is_logo: bool = False) -> str:
    """Optimize image URLs for quality."""
    if "imgix.net" not in url:
        return url
    parsed = urlparse(url)
    params = parse_qs(parsed.query)
    params.update({
        'auto': ['compress,format'],
        'q': ['100'],
        'dpr': ['3'],
        'w': ['200'] if is_logo else None,
        'h': ['200'] if is_logo else None
    })
    return f"{parsed.scheme}://{parsed.netloc}{parsed.path}?{'&'.join(f'{k}={v[0]}' for k,v in params.items() if v)}"

def search_tavily(query: str) -> str:
    url = f"{TAVILY_BASE_URL}/search"
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {TAVILY_API_KEY}"}
    payload = {"query": f"site:producthunt.com/categories {query}", "search_depth": "advanced", "include_links": True}

    try:
        response = requests.post(url, headers=headers, json=payload, verify=False)  # Disable SSL verification
        response.raise_for_status()
        results = response.json().get("results", [])

        for result in results:
            if "producthunt.com/categories" in result["url"]:
                return result["url"]

        return None  

    except Exception as e:
        print(f"⚠️ Tavily API Error: {str(e)}")
        return None



def search_y(query: str) -> list:
    """
    Searches for multiple AI tools that are Y Combinator-backed using Tavily API.

    Args:
    - query (str): The search string for AI tools.

    Returns:
    - List of URLs of YC-backed tools found, or an empty list if none are found.
    """
    url = f"{TAVILY_BASE_URL}/search"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {TAVILY_API_KEY}"
    }
    payload = {
        "query": f"{query} site:ycombinator.com/companies",  # Narrow search to YC domain
        "search_depth": "advanced",
        "include_links": True
    }

    try:
        response = requests.post(url, headers=headers, json=payload)  
        response.raise_for_status()
        results = response.json().get("results", [])

        yc_urls = []  # Create an empty list to store matching URLs

        for result in results:
            if "ycombinator.com" in result["url"]:
                yc_urls.append(result["url"])

        if not yc_urls:
            print(f"❌ No YC-backed tools found for: {query}")
        
        return yc_urls  # Returns the list of matching YC URLs

    except requests.exceptions.RequestException as e:
        print(f"⚠️ Tavily API Request Error: {str(e)}")
        return []  # Return an empty list on failure


def scrape_product_hunt(url: str) -> List[Dict[str, str]]:
    """Scrapes Product Hunt and extracts AI tool names, links, descriptions, and images."""
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, verify=False)  # Disable SSL verification
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        products = []
        product_cards = soup.find_all("section", attrs={"data-sentry-source-file": "index.tsx"})

        for card in product_cards:
            name_tag = card.find("h3", class_="inline font-medium text-dark-gray")
            link_tag = card.find("a", href=True)
            description_tag = card.find("span", class_="px-1 opacity-50")

            # ✅ **Extract and Enhance Logo**
            logo_url = None
            logo_tag = card.find("img", attrs={"data-test": lambda x: x and x.endswith("-thumbnail")})  
            if logo_tag:
                logo_url = logo_tag.get("src", "").strip()
                if not logo_url or logo_url.startswith("/"):
                    logo_url = logo_tag.get("srcset", "").split(" ")[0]  # Extract from `srcset` if needed.

            # **If No Logo, Extract Video Poster**
            if not logo_url:
                video_tag = card.find("video", class_="rounded")
                if video_tag and video_tag.get("poster"):
                    logo_url = video_tag["poster"].strip()

            # Enhance logo quality
            if logo_url:
                logo_url = enhance_image_url(logo_url, is_logo=True)

            # ✅ **Extract Screenshots**
            extra_images = []
            screenshot_selectors = [
                {"class_": "media-object"},
                {"class_": lambda x: x and "w-full" in str(x)},
                {"class_": "rounded-xl"},
                {"class_": "object-cover"}
            ]

            for selector in screenshot_selectors:
                images = card.find_all("img", **selector)
                for img in images:
                    img_url = None
                    if img.get("srcset"):
                        img_url = img["srcset"].split(" ")[0].strip()
                    elif img.get("src"):
                        img_url = img["src"].strip()
                        
                    if img_url and img_url != logo_url and img_url not in extra_images:
                        enhanced_url = enhance_image_url(img_url)
                        extra_images.append(enhanced_url)

            # Convert list of images into a **comma-separated string**
            extra_images_str = ", ".join(extra_images) if extra_images else ""

            # ✅ **Store AI Tool Data with Extracted Images**
            if name_tag and link_tag:
                name = name_tag.text.strip()
                relative_link = link_tag["href"].strip()
                product_link = f"https://www.producthunt.com{relative_link}" if relative_link.startswith("/products") else relative_link
                description = description_tag.text.strip() if description_tag else "No description available."

                if not logo_url:
                    logo_url = "https://ph-static.imgix.net/ph-logo.png"

                products.append({
                    "name": name,
                    "link": product_link,
                    "description": description,
                    "logo": logo_url,
                    "extra_images": extra_images_str  # ✅ Convert list to string
                })

        if not products:
            print("⚠️ No AI tools extracted from Product Hunt. The web structure might have changed.")

        return products

    except Exception as e:
        print(f"⚠️ Scraping error from {url}: {str(e)}")
        return []
    
Li=["https://www.ycombinator.com/companies/vogent", "https://www.ycombinator.com/companies/leaping-ai", "https://www.ycombinator.com/companies/hamming-ai", "https://www.ycombinator.com/companies/marr-labs", "https://www.ycombinator.com/companies/industry/ai-assistant"]


def scrape_y_combinator(urls: List[str]) -> List[Dict[str, str]]:
    """Scrapes Y-Combinator startup pages to extract company website links, names, and logos."""
    results = []
    headers = {"User-Agent": "Mozilla/5.0"}

    for url in urls:
        try:
            print(f"🛠 Scraping: {url}")  
            response = requests.get(url, headers=headers, verify=False)  
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")

            # ✅ Extract Tool Name   
            name_tag = soup.find("h1", class_="text-3xl font-bold")
            name = name_tag.text.strip() if name_tag else None
            print(f"🔹 Extracted Name: {name}")

            # ✅ Extract Correct Tool Website Link
            link_tag = soup.select_one("div.group.flex.flex-row.items-center.px-3.leading-none.text-linkColor a[target='_blank']")
            website = link_tag["href"].strip() if link_tag and "href" in link_tag.attrs else None

            # ✅ Ensure website is an **external link**
            if website and website.startswith("/"):
                website = None  # Ignore internal YC links

            print(f"🔹 Extracted Website: {website}")

            # ✅ Extract Tool Logo
            logo_url = None
            logo_tag = soup.find("img", class_="h-full w-full rounded-xl")
            if logo_tag and "src" in logo_tag.attrs:
                logo_url = logo_tag["src"].strip()

            print(f"🔹 Extracted Logo URL: {logo_url}")

            # ✅ Add Missing Description
            description = "Description not available."

            # ✅ Ensure Valid Entries
            if name and website:
                results.append({
                    "name": name,
                    "link": website,  
                    "logo": logo_url if logo_url else "No logo",
                    "description": description  # ✅ Ensure every tool has a description!
                })

        except Exception as e:
            print(f"⚠️ Scraping error from {url}: {str(e)}")

    return results