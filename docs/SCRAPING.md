# 🕸 Web Scraping Guide - AI Tool Aggregator

This guide explains how the system scrapes and extracts AI tool details.

---

## 📌 1️⃣ Overview  
The scraper fetches AI tool information from:
- 🔗 **Product Hunt**  
- 🚀 **Y Combinator Startups**  

It extracts:
✔ **Tool Name**  
✔ **Description**  
✔ **Logo**  
✔ **Website Link**  

---

## 📤 2️⃣ Extracting AI Tools  

The scraper follows these rules:

#### 📍 **Scraping from Product Hunt**
- Calls `scrape_product_hunt(url)`
- Extracts `name, link, description, logo, images`
- Returns in **JSON format**

#### 📍 **Scraping from Y Combinator**
- Calls `scrape_y_combinator(urls)`
- Extracts **AI startup details**
- Converts results into structured JSON

---

## 📄 3️⃣ JSON Output Example  
After scraping, AI tool data is formatted like this:

```json
{
    "tools": [
        {
            "name": "CodeGen AI",
            "description": "An AI assistant for auto-generating code.",
            "link": "https://producthunt.com/codegenai",
            "logo": "https://logo.com/codegen.png",
            "extra_images": ["https://logo.com/screenshot1.png"]
        },
        {
            "name": "AI Chat Assistant",
            "description": "An AI-powered chat automation tool.",
            "link": "https://yc.com/aichat",
            "logo": "https://logo.com/aichat.png",
            "extra_images": ["https://logo.com/aichat_ui.png"]
        }
    ]
}