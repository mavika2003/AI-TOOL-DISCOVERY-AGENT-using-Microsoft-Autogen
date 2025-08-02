import asyncio
from slack_deploy import web_client, socket_client, connect_with_retry
from config import ssl_context, SLACK_BOT_TOKEN, SLACK_APP_TOKEN
import aiohttp
from slack_sdk.web.async_client import AsyncWebClient

async def main():
    """Main loop that connects to Slack and keeps the bot handling messages continuously."""
    print("🚀 Starting Slack bot in Socket Mode...")

    if not SLACK_APP_TOKEN or not SLACK_BOT_TOKEN:
        print("❌ Error: SLACK_APP_TOKEN and SLACK_BOT_TOKEN must be set")
        return
    
    try:
        global session, web_client, socket_client   

        # ✅ Create session with SSL context  
        session = aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=ssl_context))  
        
        # ✅ Initialize Slack WebClient  
        web_client = AsyncWebClient(token=SLACK_BOT_TOKEN, ssl=ssl_context)

        # Initial connection
        await connect_with_retry()

        # Keep the connection alive with a heartbeat
        while True:
            try:
                if socket_client and not await socket_client.is_connected():
                    print("🔌 Connection lost, attempting to reconnect...")
                    await connect_with_retry()
                await asyncio.sleep(30)  # Check connection every 30 seconds
            except Exception as e:
                print(f"⚠️ Connection check error: {str(e)}")
                await asyncio.sleep(5)  # Wait before retry

    except KeyboardInterrupt:
        print("👋 Shutting down gracefully...")
        if socket_client:
            await socket_client.close()
        await session.close()

    except Exception as e:
        print(f"❌ Fatal error: {str(e)}")
        if socket_client:
            await socket_client.close()
        await session.close()
        raise
    
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Bot stopped by user")