import os
from dotenv import load_dotenv
import ssl
import certifi
from openai import OpenAI

load_dotenv()

# API Keys & Configurations
SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
SLACK_APP_TOKEN = os.getenv("SLACK_APP_TOKEN")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
TAVILY_BASE_URL = os.getenv("TAVILY_BASE_URL")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
BASE_URL = os.getenv("BASE_URL")
MODEL = os.getenv("MODEL")

# Initialize OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY, base_url=BASE_URL)

# Restore Config
config_list = [{
    "model": MODEL,
    "api_key": OPENAI_API_KEY,
    "base_url": BASE_URL
}]
llm_config = {"config_list": config_list}

# SSL context
ssl_context = ssl.create_default_context(cafile=certifi.where())