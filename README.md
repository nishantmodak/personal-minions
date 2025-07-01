# 🤖 Personal Minions

Your personal AI automation army for managing daily tasks, calendar, email, and more!

## 🎯 Overview

Personal Minions is a modular framework for creating AI-powered automation agents that handle your daily chores. Each "minion" is a specialized agent that can work independently or collaborate with others to automate your personal tasks.

## 🚀 Quick Start

### 1. Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Setup credentials (optional - will use mock data without API keys)
python main.py setup
```

### 2. Run Your First Minion

```bash
# Run weather minion once
python main.py run --agent weather

# Start the scheduler to run agents automatically
python main.py start
```

### 3. Check Status

```bash
# List available minions
python main.py list

# Check minion status
python main.py status
```

## 🤖 Available Minions

### Weather Minion ✅
- **Purpose**: Weather monitoring and forecasting
- **Features**: Current conditions, forecasts, weather alerts
- **API**: OpenWeatherMap (free tier available)
- **Schedule**: Every 30 minutes

### Coming Soon
- **Calendar Minion**: Google Calendar integration, meeting prep, scheduling
- **Email Minion**: Gmail processing, smart filtering, auto-responses
- **Todo Minion**: Task management, deadline tracking, prioritization
- **Finance Minion**: Expense tracking, budget alerts, investment monitoring

## 🏗️ Architecture

```
minions/
├── core/                    # Shared framework
│   ├── agent.py            # Base agent class
│   ├── scheduler.py        # Task scheduling
│   ├── config.py           # Configuration management
│   ├── auth.py             # Secure credential storage
│   └── utils.py            # Common utilities
├── agents/                 # Individual minions
│   └── weather_minion.py   # Weather agent
├── config/                 # Configuration files (auto-created)
├── data/                   # Local data storage (auto-created)
└── main.py                 # Main entry point
```

## 🔐 Security

- **Encrypted Storage**: API keys are encrypted using Fernet symmetric encryption
- **Local First**: All data stored locally on your machine
- **Environment Variables**: Support for .env files and environment variables
- **Secure Permissions**: Credential files have restricted access permissions

## ⚙️ Configuration

### Agent Configuration
Each agent can be configured through the `config/minions.json` file:

```json
{
  "agents": {
    "weather_minion": {
      "enabled": true,
      "location": "San Francisco,CA",
      "units": "metric",
      "schedule": "every 30 minutes"
    }
  }
}
```

### Environment Variables
Set API keys via environment variables:
```bash
export OPENWEATHER_API_KEY="your_api_key_here"
```

## 🔧 Creating Custom Minions

1. **Inherit from BaseAgent**:
```python
from core.agent import BaseAgent, AgentConfig

class MyMinion(BaseAgent):
    async def execute(self) -> Dict[str, Any]:
        # Your minion logic here
        return {"status": "completed"}
    
    def get_description(self) -> str:
        return "Description of what this minion does"
```

2. **Register with Scheduler**:
```python
from core.scheduler import scheduler

my_minion = MyMinion(config)
scheduler.register_agent(my_minion)
scheduler.schedule_agent("my_minion", "every hour")
```

## 📋 Commands

```bash
# Setup and configuration
python main.py setup          # Interactive credential setup
python main.py list           # List available agents

# Running agents
python main.py run --agent weather    # Run specific agent once
python main.py start          # Start scheduler for automatic runs

# Monitoring
python main.py status         # Show agent status and statistics
```

## 🛠️ Development

### Adding New Minions

1. Create new agent file in `agents/` directory
2. Inherit from `BaseAgent`
3. Implement required methods: `execute()` and `get_description()`
4. Add any required credentials to the auth system
5. Register agent in `main.py`

### Testing

```bash
# Run a specific agent for testing
python main.py run --agent your_agent

# Check logs in the console output
```

## 📊 Features

- **🔄 Automatic Scheduling**: Run agents at specified intervals
- **💾 Smart Caching**: Avoid unnecessary API calls with intelligent caching
- **🔐 Secure Credentials**: Encrypted storage of API keys and sensitive data
- **📈 Status Monitoring**: Track agent performance and execution history
- **🛡️ Error Handling**: Robust error handling with retries and fallbacks
- **🔧 Extensible**: Easy to add new agents and capabilities

## 🤝 Contributing

This is a personal project, but feel free to:
- Fork and create your own minions
- Share interesting agent ideas
- Report bugs or suggest improvements

## 📄 License

MIT License - Feel free to use and modify for your personal automation needs!

---

*Built with ❤️ for personal productivity and automation*