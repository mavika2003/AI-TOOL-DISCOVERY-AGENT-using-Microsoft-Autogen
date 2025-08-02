# 🤖 AI Tool Aggregator - Agent Workflow

This document outlines the full workflow of how AI tools are discovered, processed, and sent to Slack.

---

## 🔍 Overall Workflow  

The AI Tool Aggregator automates the process of discovering and recommending AI tools. It consists of the following steps:

1️⃣ **Search for AI Tools**  
   - The system uses the **Tavily API** to search for relevant AI tools from:
     - **Product Hunt**
     - **Y Combinator**  

2️⃣ **Scrape Tool Details**  
   - Extracts AI tool **names, descriptions, logos, and links** from search results via:
     - `scrape_product_hunt(url)`
     - `scrape_y_combinator(urls)`

3️⃣ **Data Matching & Enhancement**  
   - Compares scraped AI tools with an **existing Excel database** using **fuzzy matching**.
   - Generates **structured JSON descriptions** for all tools.

4️⃣ **Slack Integration**  
   - Sends the **finalized AI tool recommendations** to Slack in a formatted message.

---

## 🤖 Agents Involved  

| 🔹 Agent Name         | 🎯 Role                 | ⚡ Key Functionality |
|----------------------|----------------------|----------------------|
| **SearchAgent**     | 🌐 Web Researcher     | Finds AI tool links via web search |
| **ScrapeAgent**     | 🕷️ Data Extractor    | Scrapes detailed tool information |
| **DescriptionAgent** | 📜 Content Enhancer  | Generates enhanced tool descriptions in JSON format |

---

## 🛠 How Data Flows Through Agents  

1️⃣ `SearchAgent` fetches URLs →  
2️⃣ `ScrapeAgent` extracts AI tool details →  
3️⃣ `DescriptionAgent` enhances descriptions →  
4️⃣ Final structured JSON output sent to Slack  

💡 **Example JSON Output:**
```json
[
    {
        "name": "AI Code Generator",
        "link": "https://producthunt.com/tool",
        "description": "A tool that auto-generates code using GPT models.",
        "logo": "https://example.com/logo.png",
        "extra_images": ["https://example.com/image1.png"]
    }
]