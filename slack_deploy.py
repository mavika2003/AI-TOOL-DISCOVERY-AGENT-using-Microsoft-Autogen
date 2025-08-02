from slack_sdk.web.async_client import AsyncWebClient
from slack_sdk.socket_mode.aiohttp import SocketModeClient
from slack_sdk.socket_mode.request import SocketModeRequest
from slack_sdk.socket_mode.response import SocketModeResponse
from config import SLACK_BOT_TOKEN, SLACK_APP_TOKEN, ssl_context
import aiohttp
import asyncio
import json
from tools import find_relevant_tools
from autogen_agents import describe, process_query, manager

# Global Slack clients
web_client = AsyncWebClient(token=SLACK_BOT_TOKEN, ssl=ssl_context)
socket_client = None

async def handle_slack_message(event):
    """Handles Slack messages, fetches AI tools from web & Excel, ensures descriptions for all tools."""
    try:
        if event.get("bot_id") or not event.get("text", "").strip():
            return  

        channel_id = event["channel"]
        thread_ts = event.get("thread_ts", event.get("ts"))
        user_query = event.get("text", "").strip()

        global manager
        manager.groupchat.messages = []  # Reset chat history

        # ⏳ Notify Slack User
        await web_client.chat_postMessage(
            channel=channel_id, 
            text="⏳ *Fetching AI tools... Please wait.*", 
            thread_ts=thread_ts
        )

        # 🔍 Find AI Tools from Web (Product Hunt & Y-Combinator)
        web_extracted_tools = await process_query(user_query)

        # 🔍 **Find AI Tools from Excel**
        excel_tools = find_relevant_tools(user_query)

        # 🛠 **Merge Web Data + Excel Tools**
        all_tools = web_extracted_tools + excel_tools

        if not all_tools:
            await web_client.chat_postMessage(
                channel=channel_id, 
                text="⚠️ No relevant AI tools found.", 
                thread_ts=thread_ts
            )
            return

        # 🔄 **Step 5: Request Missing Descriptions for Excel Tools**
        tools_missing_desc = [tool for tool in all_tools if tool.get("description") in [None, "—", "Description not available."]]

        if tools_missing_desc:
            print("🔄 Requesting `DescriptionAgent` for missing descriptions...")
            manager.groupchat.messages = []

            chat_result = describe.initiate_chat(manager, message=str(tools_missing_desc), max_turns=1)

            description_output = next(
                (msg["content"] for msg in chat_result.chat_history if msg.get("name") == "DescriptionAgent"), 
                None
            )

            if description_output:
                try:
                    description_output = description_output.strip()
                    if not description_output.startswith("[") or not description_output.endswith("]"):
                        description_output = description_output.replace("```json", "").replace("```", "")

                    tools_with_descriptions = json.loads(description_output)

                    # Replace missing descriptions
                    for tool in all_tools:
                        for new_tool in tools_with_descriptions:
                            if tool["name"] == new_tool["name"]:
                                tool["description"] = new_tool["description"]

                except json.JSONDecodeError:
                    print("❌ JSON Parsing Failed! `DescriptionAgent` output was NOT valid JSON.")

        # 🔹 **Send Tools to Slack with Additional Fields**
        for tool in all_tools:
            blocks = [
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*<{tool['link']}|{tool['name'].upper()}>*\n\n{tool['description']}"
                    },
                    "accessory": {
                        "type": "image",
                        "image_url": tool.get("logo", "https://via.placeholder.com/150"),
                        "alt_text": f"{tool['name']} Logo"
                    }
                }
            ]

            # ✅ **Attach Extra Slack Message Sections for Metadata**
            if tool.get("source") == "Experiment_AI_Tools":
                blocks.append({
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"• *Team Name:* {tool.get('team_name', 'Not Provided')}\n• *Slack Channel:* {tool.get('slack_channel', 'Not Provided')}"
                    }
                })
            elif tool.get("source") == "Lowcode_Tools":
                blocks.append({
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"• *Where Used:* {tool.get('where_used', 'Not Provided')}\n• *Use Case:* {tool.get('use_case', 'Not Provided')}"
                    }
                })

            await web_client.chat_postMessage(
                channel=channel_id, 
                text=f"{tool['name']}: {tool['description']}", 
                blocks=blocks, 
                thread_ts=thread_ts  
            )

        # ✅ **Final Summary Message**
        await web_client.chat_postMessage(
            channel=channel_id, 
            text="*These AI tools will assist with chatbot development and automation!*", 
            thread_ts=thread_ts  
        )

    except Exception as e:
        print(f"❌ Fatal Error in `handle_slack_message()`: {str(e)}")


async def process_socket_mode_request(client: SocketModeClient, req: SocketModeRequest):
    """Process incoming messages & ensure continuous event handling."""
    try:
        if req.type == "events_api":
            # Acknowledge the request to avoid timeouts
            response = SocketModeResponse(envelope_id=req.envelope_id)
            await client.send_socket_mode_response(response)
            
            # ✅ Keep Listening for New Messages
            event = req.payload["event"]
            if event["type"] == "message" and not event.get("bot_id"):
                print(f"📩 Received message: {event.get('text', '')}")
                await handle_slack_message(event)  # ➡️ Keep processing all messages
                
    except Exception as e:
        print(f"⚠️ Error processing request: {str(e)}")

async def connect_with_retry():
    """Continuously connects to Slack and ensures the message listener stays active."""
    attempt = 1
    max_attempts = 3
    global socket_client, web_client

    while attempt <= max_attempts:
        try:
            print(f"⌛ Connecting to Slack (Attempt {attempt})...")
            print(f"🔑 Using App Token: {SLACK_APP_TOKEN[:10]}...")  
            print(f"🤖 Using Bot Token: {SLACK_BOT_TOKEN[:10]}...")  
            
            # Close old connection if it exists
            if socket_client:
                try:
                    if await socket_client.is_connected():
                        print("🔌 Closing existing Slack connection...")
                        await socket_client.close()
                except Exception:
                    pass  # Ignore errors during closure

            # Create new socket client
            socket_client = SocketModeClient(
                app_token=SLACK_APP_TOKEN,
                web_client=web_client,
                auto_reconnect_enabled=True  # Enable auto-reconnect
            )

            # Set up event listeners
            socket_client.socket_mode_request_listeners.clear()
            socket_client.socket_mode_request_listeners.append(process_socket_mode_request)

            # Connect
            await socket_client.connect()
            print("✅ Connected to Slack")
            print("✅ Bot is ready to receive messages!")
            return True

        except Exception as e:
            print(f"⚠️ Slack Connection Failed (Attempt {attempt}): {str(e)}")
            attempt += 1
            if attempt <= max_attempts:
                await asyncio.sleep(5)  # Wait before retry
            else:
                print("❌ Failed to connect after multiple attempts")
                return False

    return False