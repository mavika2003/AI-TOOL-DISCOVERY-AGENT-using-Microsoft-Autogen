from autogen import GroupChat, GroupChatManager, ConversableAgent, register_function, AssistantAgent
from config import llm_config
from tools import search_tavily, search_y, scrape_product_hunt, scrape_y_combinator
import json

search = ConversableAgent(
    name="SearchAgent",
    system_message="""You are a helpful AI assistant with access to internet search capabilities.
    Your tasks:
    1️⃣ Use `search_tavily(query)` API to find the best **Product Hunt** category URL.  
    2️⃣ Use `search_y(query)` API to find matching **Y Combinator (YC)** company URLs.  
       
    🔵 **STRICT RULES**:
    - Call BOTH `search_tavily(query)` and `search_y(query)`.  
    - Return their results as a JSON object:
      ```json
      {
          "product_hunt_url": "<ProductHunt_URL>",
          "y_combinator_urls": ["<YC_URL_1>", "<YC_URL_2>", ...]
      }
      ```
    - DO NOT filter results or modify them.
    """,
    llm_config=llm_config,
)

scrape = ConversableAgent(
    name="ScrapeAgent",
    system_message="""You extract AI tools from URLs found by `SearchAgent`.

    🔵 **STRICT RULES**:
    - Call `scrape_product_hunt(url)` to scrape the **Product Hunt page**.  
    - Call `scrape_y_combinator(urls)` to scrape **each YC-backed startup's page**.  
    - Merge results into a **single list of AI tools**.
    - Return ONLY the extracted tools in JSON format:
      ```json
      [
          {"name": "Tool1", "link": "https://tool1.com", "logo": "https://logo1.png", "extra_images": ["https://img1.png"]},
          {"name": "Tool2", ...}
      ]
      ```
    - DO NOT add extra text. DO NOT modify extracted data.
    """,
    llm_config=llm_config
)

describe = AssistantAgent(
    name="DescriptionAgent",
    system_message="""You generate structured JSON AI tool descriptions based on `ScrapeAgent`'s tool list.

    For each AI tool in the list provided by ScrapeAgent (including both Product Hunt and Y Combinator tools), generate a concise 2-3 sentence technical description that highlights:
    - What the tool does
    - Key AI features
    - Use case

    STRICT RULES:  
    - Process ALL tools in the input, including those from Y Combinator
    - For tools with "Description not available", generate an appropriate description based on the company name and any available context
    - ALWAYS return a JSON array (NO MARKDOWN! NO EXTRA TEXT!):  
    [
        {"name": "Tool Name", "link": "https://tool.com", "description": "AI tool functionality", "logo": "https://logo.png", "extra_images": ["https://image1.png"]}
    ]  
    - DO NOT return plain text, Markdown, or any extra headers
    - The response **MUST** be a valid JSON **array** with the correct fields
    - Use the exact same structure as the input, but add your generated descriptions
    - Ensure every tool has a meaningful description, even if you need to generate one
    """,
    llm_config=llm_config,
)

user_proxy = ConversableAgent(name="User", human_input_mode="NEVER", llm_config=False, code_execution_config=False)


register_function(
    search_tavily,
    caller=search,
    executor=user_proxy,
    name="search_tavily",
    description="Find a Product Hunt URL for a given query."
)

register_function(
    search_y,
    caller=search,
    executor=user_proxy,
    name="search_y",
    description="Find multiple Y Combinator startup URLs for a given query."
)

register_function(
    scrape_product_hunt,
    caller=scrape,
    executor=user_proxy,
    name="scrape_product_hunt",
    description="Extract AI tool names, website links, logos, and images from a Product Hunt page."
)

register_function(
    scrape_y_combinator,
    caller=scrape,
    executor=user_proxy,
    name="scrape_y_combinator",
    description="Extract AI tool details from a list of Y Combinator startup pages."
)
    
groupchat = GroupChat(
    agents=[user_proxy, search, scrape, describe],
    messages=[],
    max_round=4,
)


# **🛠️ Chat Manager for AutoGen**
manager = GroupChatManager(groupchat=groupchat, llm_config=llm_config)

# **🔄 Resume Chat & Pass URL to ScrapeAgent**
# **🔄 Resume & Pass Data Through AutoGen Agents**
def resume_and_continue(chat_result):
    """Pass URL to ScrapeAgent, then pass AI tools to DescriptionAgent. Ends chat appropriately."""
    
    # Get Serialized Messages
    messages_json = manager.messages_to_string(chat_result.chat_history)

    last_agent, last_message = manager.resume(messages=messages_json)

    # Ensure SearchAgent Found a Valid URL
    if last_agent is search and "producthunt.com/categories" in last_message:
        print("🔄 Passing URL to ScrapeAgent for Data Extraction...")
        chat_result = scrape.initiate_chat(manager, message=last_message, clear_history=False)

        # Get Scraping Results
        scrape_output = next((msg["content"] for msg in chat_result.chat_history if msg.get("name") == "ScrapeAgent"), None)

        # STOP IF NO TOOLS WERE FOUND
        if not scrape_output or scrape_output == "No AI tools found.":
            print("❌ ScrapeAgent FAILED. Ending chat early.")
            return chat_result

        # Pass Scraped AI Tools to DescriptionAgent and END CHAT
        print("🔄 Sending Extracted AI Tools to DescriptionAgent...")
        chat_result = describe.initiate_chat(
            manager, 
            message=str(scrape_output), 
            clear_history=False,
            max_turns=1  # ✨ Add this to ensure chat ends after description
        )
        
        # ✨ Force end the chat after getting descriptions
        manager.groupchat.messages = []  # Clear messages
        return chat_result
    
    return chat_result

async def process_query(query):
    """Runs AutoGen pipeline to get AI tool recommendations and ensures missing descriptions are filled."""
    try:
        # Reset the AutoGen conversation
        global manager
        manager.groupchat.messages = []
        chat_result = user_proxy.initiate_chat(manager, message=query, max_turns=5)

        chat_result = resume_and_continue(chat_result)

        # Fetch Agent Outputs
        search_output = next((msg["content"] for msg in chat_result.chat_history if msg.get("name") == "SearchAgent"), None)
        scrape_output = next((msg["content"] for msg in chat_result.chat_history if msg.get("name") == "ScrapeAgent"), None)
        description_output = next((msg["content"] for msg in chat_result.chat_history if msg.get("name") == "DescriptionAgent"), None)

        # Handle Empty Responses
        if not scrape_output or scrape_output == "No AI tools found.":
            return []

        if not description_output:
            return []
        
        try:
            if isinstance(description_output, str):  
                description_output = description_output.strip()
                if not description_output.startswith("[") or not description_output.endswith("]"):
                    description_output = description_output.replace("```json", "").replace("```", "")
                description_output = json.loads(description_output)  

            # Ensure all tools have descriptions and remove duplicates
            if isinstance(description_output, list):
                # Remove duplicates based on tool name and link
                seen = set()
                unique_tools = []
                for tool in description_output:
                    tool_key = (tool.get('name', ''), tool.get('link', ''))
                    if tool_key not in seen and all(k in tool for k in ['name', 'link', 'description']):
                        seen.add(tool_key)
                        unique_tools.append(tool)
                return unique_tools

            print("❌ ERROR: `DescriptionAgent` returned an invalid JSON format!")
            return []
        except json.JSONDecodeError:
            print("❌ JSON Parsing Failed! `DescriptionAgent` output was NOT valid JSON.")
            return []

    except Exception as e:
        print(f"❌ Fatal Error in `process_query()`: {str(e)}")
        return []