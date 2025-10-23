# LangSmith Setup Guide

Monitor your AI agent's chat messages, tool calls, and debug LangGraph issues with LangSmith.

## Quick Setup (3 minutes)

### 1. Get Your API Key
1. Visit [smith.langchain.com](https://smith.langchain.com/)
2. Sign up (free account available)
3. Go to **Settings** → **API Keys**
4. Create and copy your API key

### 2. Update `.env` File
```properties
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_pt_xxxxxxxxxxxxx  # Your actual key here
```

### 3. Restart App
```bash
source venv/bin/activate
reflex run
```

### 4. View Traces
Visit [smith.langchain.com](https://smith.langchain.com/) and click "daily-use-agents" project.

## What You'll See

Every request creates a trace showing:
- User input and AI response
- Which tools were called
- Execution time and token usage
- Errors with full stack traces
- API costs

## Troubleshooting

**Not seeing traces?**
- Check API key is correct in `.env`
- Verify `LANGCHAIN_TRACING_V2=true`
- Restart the app
- Wait 10-15 seconds

**Disable tracing temporarily:**
```properties
LANGCHAIN_TRACING_V2=false
```

## Resources
- Dashboard: [smith.langchain.com](https://smith.langchain.com/)
- Documentation: [docs.smith.langchain.com](https://docs.smith.langchain.com/)
