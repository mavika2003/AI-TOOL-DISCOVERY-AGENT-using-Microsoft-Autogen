# 🤝 Contributing to AI Tool Aggregator

Thank you for considering contributing to this project! We welcome all contributions, whether it's fixing bugs, adding new features, improving documentation, or optimizing performance.

---

## ✨ How to Contribute

1. **Fork the Repository**  
   - Navigate to the repository:  
      👉 [AI Tool Aggregator GitHub Repo](https://github.com/yourusername/ai-tool-aggregator)  
   - Click the **"Fork"** button in the top right corner.
   - Clone your forked repository to your local machine:
     ```bash
     git clone https://github.com/yourusername/ai-tool-aggregator.git
     cd ai-tool-aggregator
     ```

2. **Create a New Branch**  
   - Always create a new branch for your changes.
     ```bash
     git checkout -b feature/my-new-feature
     ```
   - Keep branch names relevant to your feature or bug fix.

3. **Set Up the Development Environment**  

   - Install necessary dependencies:
     ```bash
     pip install -r requirements-dev.txt
     ```
   - Set up environment variables:
     ```ini
     SLACK_BOT_TOKEN=your-slack-bot-token
     SLACK_APP_TOKEN=your-slack-app-token
     TAVILY_API_KEY=your-tavily-api-key
     OPENAI_API_KEY=your-openai-api-key
     BASE_URL=https://api.openai.com/v1
     MODEL=gpt-4-turbo
     ```
   - Run the bot to ensure correct setup:
     ```bash
     python app.py
     ```

---

## 🚀 Contribution Workflow

1️⃣ **Make Your Changes**  
   - Develop your feature or fix in your branch.
   - Follow the [Code Guidelines](#code-style-guidelines).

2️⃣ **Test Your Code**  
   - Ensure everything runs smoothly.
   - Run unit tests before pushing:
     ```bash
     pytest
     ```

3️⃣ **Commit Your Changes**  
   - Write clear, descriptive commit messages:
     ```bash
     git commit -m "🚀 Added feature: AI tool enhancement"
     ```
   - Follow **conventional commit format**:
     ```
     🎉 Initial Commit
     🌟 Added Slack integration
     🐛 Fixed bug in parsing logic
     🔧 Refactored scraping functions
     📚 Updated README documentation
     ```

4️⃣ **Push to Your Fork**  
   ```bash
   git push origin feature/my-new-feature