# grok-chat-cli

A tiny command-line chat client for the [xAI Grok API](https://docs.x.ai), written in pure Python — no third-party packages, just the standard library.

## Features

- Interactive multi-turn conversations with full history
- Streaming responses (tokens print as they arrive, SSE under the hood)
- `/reset` to clear history and `/exit` to quit, right inside the REPL
- `--model`, `--system` and `--temperature` flags
- One-shot mode (`--once`) for piping prompts in scripts
- Reads your key from the `XAI_API_KEY` environment variable — never hard-code it

## Installation

You need Python 3.9 or newer. There is nothing to install:

```bash
git clone https://github.com/Ray-melody/grok-chat-cli.git
cd grok-chat-cli
```

## Quick start

Get an API key from the [xAI console](https://console.x.ai), then:

```bash
export XAI_API_KEY="xai-..."
python3 grok_chat.py
```

## Usage

```bash
# Interactive chat with the default model (grok-4)
python3 grok_chat.py

# Pick a different model and persona
python3 grok_chat.py --model grok-4 --system "You are a terse shell expert."

# One-shot question from a pipe
echo "Explain the difference between TCP and UDP" | python3 grok_chat.py --once

# Disable streaming in interactive mode
python3 grok_chat.py --no-stream
```

Inside the REPL:

| Command  | Effect                              |
| -------- | ----------------------------------- |
| `/reset` | Clear the conversation history      |
| `/exit`  | Quit (Ctrl-D and Ctrl-C also work)  |

## Project structure

```text
grok-chat-cli/
├── grok_chat.py            # The whole client (argparse + urllib + SSE parsing)
├── examples/
│   └── example-session.md  # A recorded sample session
├── requirements.txt        # Empty on purpose: standard library only
├── LICENSE
└── README.md
```

## Notes

- The Grok API is OpenAI-compatible; this client posts to `https://api.x.ai/v1/chat/completions`.
- If `XAI_API_KEY` is missing you get a clear error message instead of a stack trace.

## License

MIT — see [LICENSE](LICENSE).
