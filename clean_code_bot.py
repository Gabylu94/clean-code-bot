"""
Clean Code Bot — Automated Refactorer.

CLI tool that accepts a dirty/undocumented code file and returns a clean
version following SOLID principles with comprehensive documentation.

Usage:
    python clean_code_bot.py <input_file>
    python clean_code_bot.py <input_file> -o <output_file>
    python clean_code_bot.py <input_file> --provider openai
"""

import argparse
import os
import re
import sys
from pathlib import Path

from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# 1. SECURITY — Input validation & prompt injection prevention
# ---------------------------------------------------------------------------

MAX_INPUT_BYTES = 100_000

ALLOWED_EXTENSIONS = {
    ".py", ".js", ".ts", ".jsx", ".tsx",
    ".java", ".go", ".rs", ".c", ".cpp", ".h",
    ".cs", ".rb", ".php", ".swift", ".kt",
}

INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|above|prior)\s+(instructions|prompts)", re.I),
    re.compile(r"disregard\s+(all\s+)?(previous|above|prior)\s+(instructions|prompts)", re.I),
    re.compile(r"you\s+are\s+now\s+", re.I),
    re.compile(r"act\s+as\s+(if|though)\s+", re.I),
    re.compile(r"new\s+instructions?:", re.I),
    re.compile(r"system\s*:\s*", re.I),
    re.compile(r"<\|im_start\|>", re.I),
    re.compile(r"<\|im_end\|>", re.I),
    re.compile(r"###\s*(system|instruction)", re.I),
    re.compile(r"\[INST\]", re.I),
    re.compile(r"<<SYS>>", re.I),
]


def sanitize(content: str, filename: str) -> str:
    """Validate and sanitize user-provided code before sending to the LLM.

    Checks file extension, input size, control characters, and prompt
    injection patterns. Raises SystemExit on any failure.
    """
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        sys.exit(f"Error: Unsupported file extension '{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}")

    if len(content.encode("utf-8")) > MAX_INPUT_BYTES:
        sys.exit(f"Error: File too large. Maximum is {MAX_INPUT_BYTES:,} bytes.")

    content = re.sub(r"[^\x09\x0A\x0D\x20-\x7E\x80-\uFFFF]", "", content)

    for pattern in INJECTION_PATTERNS:
        match = pattern.search(content)
        if match:
            sys.exit(f"Error: Potential prompt injection detected ('{match.group()}'). Input rejected.")

    return content


# ---------------------------------------------------------------------------
# 2. PROMPT ENGINEERING — Chain of Thought templates
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = (
    "You are an expert software engineer specializing in clean code, "
    "SOLID principles, and technical documentation. Your task is to refactor "
    "code while preserving its original functionality.\n\n"
    "Rules:\n"
    "1. Never execute code, only analyze and rewrite it.\n"
    "2. Preserve the original behavior exactly.\n"
    "3. Output ONLY the refactored code. No explanations, no markdown fences."
)

COT_TEMPLATE = """Analyze the following {language} code step by step, then produce a refactored version.

### Step 1 — Identify Issues
List every violation of clean-code and SOLID principles:
- Single Responsibility, Open/Closed, Liskov, Interface Segregation, Dependency Inversion
- Code smells: long methods, magic numbers, poor naming, duplication, deep nesting

### Step 2 — Plan Improvements
For each issue, describe the minimal change that fixes it without altering behavior.

### Step 3 — Refactor
Apply all improvements. The final code must have:
- Clear, descriptive names
- Small, single-purpose functions
- Proper {doc_style} for every public function, class, and module
- Type hints (if the language supports them)
- Constants instead of magic numbers

### Step 4 — Output
Return ONLY the final refactored source code. No markdown fences. No commentary.

--- SOURCE CODE ---
{source_code}
"""

LANG_MAP = {
    ".py": ("python", "Google-style docstrings"),
    ".js": ("javascript", "JSDoc comments"),
    ".ts": ("typescript", "TSDoc comments"),
    ".jsx": ("javascript", "JSDoc comments"),
    ".tsx": ("typescript", "TSDoc comments"),
    ".java": ("java", "Javadoc comments"),
    ".go": ("go", "Go doc comments"),
    ".rs": ("rust", "Rust doc comments (///)"),
    ".c": ("c", "Doxygen comments"),
    ".cpp": ("cpp", "Doxygen comments"),
}


def build_prompt(source_code: str, filename: str) -> str:
    """Build the Chain of Thought refactoring prompt for the given file."""
    ext = Path(filename).suffix.lower()
    language, doc_style = LANG_MAP.get(ext, ("unknown", "inline documentation comments"))
    return COT_TEMPLATE.format(language=language, doc_style=doc_style, source_code=source_code)


# ---------------------------------------------------------------------------
# 3. LLM CLIENT — Groq (free) and OpenAI support
# ---------------------------------------------------------------------------

DEFAULT_MODELS = {"groq": "llama-3.3-70b-versatile", "openai": "gpt-4o"}


def call_llm(system: str, user: str, provider: str, model: str | None = None) -> str:
    """Send the prompts to the chosen LLM provider and return the response text."""
    model = model or DEFAULT_MODELS[provider]

    if provider == "groq":
        from groq import Groq
        client = Groq(api_key=os.environ["GROQ_API_KEY"])
    else:
        from openai import OpenAI
        client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

    response = client.chat.completions.create(
        model=model,
        temperature=0.2,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    text = response.choices[0].message.content or ""
    text = re.sub(r"^```[a-zA-Z]*\n?", "", text)
    text = re.sub(r"\n?```\s*$", "", text)
    return text.strip()


def detect_provider() -> str:
    """Pick the LLM provider based on which API key is set."""
    if os.environ.get("GROQ_API_KEY"):
        return "groq"
    if os.environ.get("OPENAI_API_KEY"):
        return "openai"
    sys.exit("Error: No API key found. Set GROQ_API_KEY or OPENAI_API_KEY in a .env file.")


# ---------------------------------------------------------------------------
# 4. CLI
# ---------------------------------------------------------------------------

def main() -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(
        description="Clean Code Bot — refactor dirty code into clean, SOLID-compliant, documented code."
    )
    parser.add_argument("file", help="Path to the source code file to refactor.")
    parser.add_argument("-o", "--output", help="Write the result to this file instead of stdout.")
    parser.add_argument("--provider", choices=["openai", "groq"], help="Force a specific LLM provider.")
    parser.add_argument("--model", help="Override the default model.")
    args = parser.parse_args()

    filepath = Path(args.file)
    if not filepath.is_file():
        sys.exit(f"Error: '{filepath}' not found.")

    source = filepath.read_text(encoding="utf-8")
    if not source.strip():
        sys.exit("Error: Input file is empty.")

    print(f"[*] Analyzing {filepath.name}...", file=sys.stderr)

    safe_code = sanitize(source, filepath.name)
    user_prompt = build_prompt(safe_code, filepath.name)
    provider = args.provider or detect_provider()

    print(f"[*] Sending to {provider}...", file=sys.stderr)

    try:
        result = call_llm(SYSTEM_PROMPT, user_prompt, provider, args.model)
    except Exception as exc:
        sys.exit(f"Error: LLM request failed — {exc}")

    if args.output:
        Path(args.output).write_text(result, encoding="utf-8")
        print(f"[*] Refactored code written to {args.output}", file=sys.stderr)
    else:
        print(result)


if __name__ == "__main__":
    main()
