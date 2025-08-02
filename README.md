# AI Tool Aggregator with Slack Integration 🤖

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![AutoGen](https://img.shields.io/badge/powered%20by-AutoGen-blue.svg)](https://microsoft.github.io/autogen/)
[![Slack API](https://img.shields.io/badge/Slack-API-4A154B.svg)](https://api.slack.com/)

An intelligent system that aggregates AI tools from multiple sources, enhances their descriptions using AI agents, and deploys them directly to Slack channels.

## 🚀 Slack Deployment Example

Below is an example of AI Tool recommendations posted in Slack via the bot:

### 📌 AI Tools Posted in Slack
#### **Tools from Product Hunt**  
![Respeecher Marketplace](images/1.png)


#### **Tools from Y-Combinator**
![Vogent](images/6.png)

##### **Rest of the ouput samples in 'images' directory**

---

---

## Features ✨

- 🚀 **Slack Integration** – Deploy AI tool insights directly into Slack channels.
- 🔍 **Multi-Source Scraping** – Aggregates tools from Product Hunt and Y Combinator.
- 🤖 **AI-Powered Agents**:
  - Automated search, extraction, and enhancement of tool data.
- 📊 **Excel Database Support** – Merges scraped data with existing datasets.
- 🖼 **Image Processing** – Extracts logos & screenshots for visual clarity.

---

## Installation 📦

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/yourusername/AI_Tool_Discovery.git
cd AI_Tool_Discovery
```

### 2️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```

### Prerequisites

✔ **Python 3.10+**  
✔ **Slack bot tokens**  
✔ **API keys for Tavily & OpenAI**  

---

## Configuration ⚙️

Create a `.env` file in the root directory and add:

```ini
SLACK_BOT_TOKEN=your_slack_bot_token
SLACK_APP_TOKEN=your_slack_app_token
TAVILY_API_KEY=your_tavily_api_key
OPENAI_API_KEY=your_openai_api_key
BASE_URL=your_openai_base_url
MODEL=gpt-4-turbo
```

---

## Usage 🚀

### ▶ Start the Bot
```bash
python app.py
```

### 💬 Interacting via Slack

Send a message in Slack:

```
@AIToolBot find [query]
# Example: @AIToolBot find AI development tools
```

The bot will respond with relevant AI tools and descriptions.

---

## AI Agents Overview 🤖

| Agent              | Role              | Key Functions                                          |
|--------------------|------------------|-------------------------------------------------------|
| `SearchAgent`     | Web Researcher    | Finds AI tool links from Product Hunt & YC          |
| `ScrapeAgent`     | Data Extractor    | Extracts names, descriptions, images, and links     |
| `DescriptionAgent`| Content Enhancer  | Enhances tool descriptions with contextual AI       |

---

## Data Sources 🌐

### 🔗 Product Hunt
- Extracts:
  - **Tool Names**  
  - **Descriptions**  
  - **Logos & Screenshots**  
  - **Direct Website Links**  

### 🚀 Y Combinator
- Scrapes startup listings for:
  - **AI Tool Capabilities**
  - **Technical Specs**
  - **Deployment Details**

---

## Documentation 📚

📖 Detailed technical documentation:

- [🔄 Agent Workflow](docs/WORKFLOW.md)
- [🛠 Slack Setup Guide](docs/SLACK_SETUP.md)
- [🕸 Web Scraping Details](docs/SCRAPING.md)

---

## Contributing 🤝

We ❤️ contributions! Follow these steps to contribute:

### 🛠 Set Up Development Environment

```bash
# Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate

# Install development dependencies
pip install -r requirements-dev.txt
```

### 🚀 Contribution Workflow

🚀 **Fork** → 🚀 **Branch (`feature/my-feature`)** → 🚀 **Commit & Push** → 🚀 **Pull Request**  

See [CONTRIBUTING.md](docs/CONTRIBUTING.md) for full contribution guidelines.

---

## Acknowledgements 🏆

💡 **Powered by:**  
- [Microsoft AutoGen](https://microsoft.github.io/autogen/) for AI processing.  
- [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/) for web scraping.  
- [Slack API](https://api.slack.com/) for seamless integration.  

---

🔹 **Developed with ❤️ by [Your Name/Team]**