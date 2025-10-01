# ASIS:ANRIL
## Axel Sub Isolated System: Automatic NetRunner Interface LLM

A sophisticated dual-agent AI system for security research and reconnaissance, powered by Grok-4 and BlackArch Linux.

## System Architecture

ASIS:ANRIL manages two specialized AI agents that work in tandem:

### 🕵️ Mole Agent (Information Gathering & Reconnaissance)
- Deep information gathering about targets
- OSINT (Open Source Intelligence) operations
- Tool recommendation and selection
- Target analysis for websites, persons, and files

### 🎯 Rumer Agent (Strategy & Execution)
- Strategic planning and mission execution
- Attack vector analysis
- Tool orchestration and deployment
- Action-oriented decision making

## Features

- **Dual-Agent Architecture**: Specialized agents with distinct roles
- **BlackArch Integration**: Full access to 2000+ security tools via Docker
- **Intelligent Tool Selection**: Agents recommend and use appropriate tools
- **Multi-Terminal Execution**: Parallel command execution across multiple terminals
- **Memory System**: Persistent storage of reconnaissance data
- **Agent Communication**: Seamless handoff between Mole and Rumer
- **JSON Command Protocol**: Structured command execution interface

## Prerequisites

- Python 3.10+
- Docker
- BlackArch Linux Docker container
- XAI API access (Grok-4)
- Fedora Linux (or compatible system with zsh)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ASIS:ANRIL
```

2. Run setup:
```bash
./setup.sh
```

3. Configure environment (API key already set):
```bash
# Verify .env file
cat .env
```

## Usage

### Starting a Mission

```bash
source activate.sh
python main.py mission "Gather information about example.com" --agent mole
```

### Interactive Mode

```bash
source activate.sh
python main.py interactive --agent mole
```

### Specifying Starting Agent

```bash
# Start with Mole (default for reconnaissance)
python main.py --agent mole --mission "OSINT on target person"

# Start with Rumer (for direct action)
python main.py --agent rumer --mission "Execute penetration test"
```

## JSON Command Protocol

Agents communicate using a structured JSON protocol:

```json
{
  "SendTo": "zsh-local | bash-blackarch | system",
  "Body": "command or special directive"
}
```

### SendTo Options
- `zsh-local`: Execute in local Fedora zsh shell
- `bash-blackarch`: Execute in BlackArch Docker container
- `system`: Send to system interface

### Body Commands
- **Tool commands**: `nmap -sV target.com`, `sqlmap -u URL`, etc.
- **File operations**: `cp`, `rm`, `grep`, etc.
- **Special directives**:
  - `done`: Mission accomplished
  - `memo <info>`: Store information in system memory
  - `torumer <ask>`: Transfer control to Rumer with sub-mission
  - `tomole <ask>`: Transfer control to Mole with sub-mission

## Project Structure

```
ASIS:ANRIL/
├── main.py                 # Entry point
├── config/
│   ├── __init__.py
│   └── settings.py         # Configuration management
├── core/
│   ├── __init__.py
│   ├── system_interface.py # Main system controller
│   ├── command_parser.py   # JSON command parser
│   └── terminal_manager.py # Terminal execution manager
├── agents/
│   ├── __init__.py
│   ├── base_agent.py       # Base agent class
│   ├── mole_agent.py       # Mole implementation
│   └── rumer_agent.py      # Rumer implementation
├── memory/
│   ├── __init__.py
│   └── memo_store.py       # Memory storage system
├── utils/
│   ├── __init__.py
│   ├── grok_client.py      # Grok-4 API client
│   └── blackarch_tools.py  # BlackArch tool utilities
├── tests/
│   └── ...
├── requirements.txt
├── .env.example
└── README.md
```

## Security Notice

⚠️ **WARNING**: This system provides access to powerful security tools. Use responsibly and only on systems you own or have explicit permission to test.

- Always obtain proper authorization before conducting security assessments
- Follow responsible disclosure practices
- Comply with local laws and regulations
- Use in isolated environments for testing

## License

[Your License Here]

## Contributing

Contributions are welcome! Please read CONTRIBUTING.md for details.

## Disclaimer

This tool is for educational and authorized security research purposes only. The authors are not responsible for misuse or damage caused by this software.

