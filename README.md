# Clean Code Bot

CLI tool that accepts a dirty or undocumented code file and returns a clean version following SOLID principles with comprehensive documentation (Docstrings / JSDoc).

## Setup

```bash
# Clone or download the project
cd clean-code-bot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file with your API key (pick one):

```
GROQ_API_KEY=gsk_your_key_here
```

or

```
OPENAI_API_KEY=sk-your_key_here
```

## Usage

```bash
# Print refactored code to terminal
python clean_code_bot.py examples/before/user_manager.py

# Save to a file
python clean_code_bot.py examples/before/user_manager.py -o cleaned.py

# Force a specific provider
python clean_code_bot.py examples/before/cart.js --provider openai
```

## How It Works

1. **Security** — Validates file extension, enforces size limits, and scans for prompt injection patterns before anything reaches the LLM.
2. **Prompt Engineering (Chain of Thought)** — A CoT template forces the LLM to first identify SOLID violations, then plan fixes, then produce the refactored output.
3. **LLM Call** — Sends the code to Groq (free tier) or OpenAI and returns the cleaned result.

## Project Structure

```
clean-code-bot/
├── clean_code_bot.py      # Source script (all logic in one file)
├── requirements.txt
├── .gitignore
├── README.md
└── examples/
    ├── before/            # Dirty code samples
    └── after/             # Clean refactored versions
```

## Supported Languages

Python, JavaScript, TypeScript, Java, Go, Rust, C/C++, C#, Ruby, PHP, Swift, Kotlin.
