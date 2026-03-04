# Autonomous GitHub Agent

A self-sustaining software agent that simulates human-like GitHub activity for full-stack development.

## Features

- **Autonomous Operation**: Runs automatically via GitHub Actions
- **Human-Like Behavior**: Injects realistic noise and uses casual commit messages
- **Full-Stack Development**: Creates React, Next.js, Node.js, and Python projects
- **Self-Healing**: Validates code and automatically fixes errors
- **State Persistence**: Remembers progress across runs using state.json

## Requirements

- GitHub account with Personal Access Token
- OpenRouter API key
- Python 3.10+

## Setup

1. **Create Secrets**:
   - `OPENROUTER_API_KEY`: Your OpenRouter API key
   - `GITHUB_TOKEN`: Your GitHub Personal Access Token

2. **Enable Workflow**: The agent runs automatically every 24 hours via GitHub Actions.

3. **Manual Trigger**: You can also run the workflow manually from the Actions tab.

## How It Works

1. **Idle State**: Brainstorms new project ideas
2. **Project Creation**: Creates GitHub repo and initializes project
3. **Development**: Generates and commits code features incrementally
4. **Validation**: Ensures all code is functional and error-free
5. **Persistence**: Saves state for continuous development

## Configuration

The agent automatically configures itself using environment variables:
- `OPENROUTER_API_KEY`: Required for LLM access
- `GITHUB_TOKEN`: Required for GitHub API access

## Project Structure

```
├── main.py              # Main orchestrator
├── validator.py         # Code validation and self-healing
├── state.json           # Persistent state (auto-created)
└── .github/
    └── workflows/
        └── autonomous-agent.yml  # GitHub Actions workflow
```

## License

MIT License - Feel free to modify and use for your own autonomous development needs.