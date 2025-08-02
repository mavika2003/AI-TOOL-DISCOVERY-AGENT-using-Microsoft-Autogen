# 🛠 AI Tool Aggregator - Slack Integration Guide

This guide explains how to set up Slack integration to receive AI tool recommendations in a Slack channel.

---

## 1️⃣ 🔌 Creating a Slack Bot  

1. **Go to the Slack API dashboard**:  
   - Open [Slack API Apps Dashboard](https://api.slack.com/apps).
   - Click **Create New App** → **From Scratch**.
   - Select your workspace and name the bot (e.g., `AI Tool Bot`).

2. **Create & Assign Permissions**  
   - Navigate to **OAuth & Permissions**.
   - **Add required scopes** under `Bot Token Scopes`:
     - `chat:write` (To send messages)
     - `files:write` (If sending images)
     - `users:read` (To identify team members)

---

## 2️⃣ 🔑 Obtain Slack API Tokens  

Go to **OAuth & Permissions** and click "Install to Workspace". This generates:  

- **SLACK_BOT_TOKEN** → Token for bot actions.
- **SLACK_APP_TOKEN** → Token for WebSocket connection.

**Example `.env` file setup:**
```ini
SLACK_BOT_TOKEN=xoxb-your-token-here
SLACK_APP_TOKEN=xapp-your-token-here