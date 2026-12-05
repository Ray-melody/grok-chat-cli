#!/usr/bin/env python3
"""grok-chat-cli: a small command-line chat client for the xAI Grok API.

The Grok API is OpenAI-compatible, so this client talks to
https://api.x.ai/v1/chat/completions using only the Python standard
library (urllib). It supports multi-turn conversations and streaming
responses in the terminal.

Usage:
    export XAI_API_KEY="xai-..."
    python3 grok_chat.py
    python3 grok_chat.py --model grok-4 --system "You are a terse assistant."
    echo "Explain recursion in one paragraph" | python3 grok_chat.py --once
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

API_URL = "https://api.x.ai/v1/chat/completions"
DEFAULT_MODEL = "grok-4"
DEFAULT_SYSTEM_PROMPT = "You are Grok, a helpful AI assistant."


class ChatError(RuntimeError):
    """Raised when the API returns an error or cannot be reached."""


class GrokChat:
    """Stateful multi-turn chat session against the Grok API."""

    def __init__(self, api_key: str, model: str = DEFAULT_MODEL,
                 system_prompt: str = DEFAULT_SYSTEM_PROMPT,
                 temperature: float = 0.7) -> None:
        if not api_key:
            raise ChatError(
                "No API key found. Set the XAI_API_KEY environment variable:\n"
                "    export XAI_API_KEY=\"xai-...\"\n"
                "You can create a key in the xAI console: https://console.x.ai"
            )
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.messages = [{"role": "system", "content": system_prompt}]

    def reset(self) -> None:
        """Drop the conversation history, keeping the system prompt."""
        system = self.messages[0]
        self.messages = [system]

    # -- API plumbing -----------------------------------------------------

    def _request(self, stream: bool):
        payload = {
            "model": self.model,
            "messages": self.messages,
            "temperature": self.temperature,
            "stream": stream,
        }
        request = urllib.request.Request(
            API_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )
        try:
            return urllib.request.urlopen(request, timeout=120)
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")
            raise ChatError(f"API returned HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise ChatError(f"Could not reach the Grok API: {exc.reason}") from exc

    # -- Conversation -----------------------------------------------------

    def send(self, user_text: str) -> str:
        """Send one message without streaming and return the full reply."""
        self.messages.append({"role": "user", "content": user_text})
        with self._request(stream=False) as response:
            data = json.loads(response.read().decode("utf-8"))
        reply = data["choices"][0]["message"]["content"]
        self.messages.append({"role": "assistant", "content": reply})
        return reply

    def send_streaming(self, user_text: str, out=sys.stdout) -> str:
        """Send one message and print tokens as they arrive (SSE stream)."""
        self.messages.append({"role": "user", "content": user_text})
        chunks: list[str] = []
        with self._request(stream=True) as response:
            for raw_line in response:
                line = raw_line.decode("utf-8").strip()
                if not line.startswith("data:"):
                    continue
                data = line[len("data:"):].strip()
                if data == "[DONE]":
                    break
                try:
                    event = json.loads(data)
                except json.JSONDecodeError:
                    continue
                delta = event["choices"][0].get("delta", {})
                token = delta.get("content") or ""
                if token:
                    chunks.append(token)
                    out.write(token)
                    out.flush()
        out.write("\n")
        reply = "".join(chunks)
        self.messages.append({"role": "assistant", "content": reply})
        return reply


def repl(chat: GrokChat) -> None:
    """Interactive read-eval-print loop."""
    print(f"Connected to {chat.model}. Type /reset to start over, /exit to quit.")
    while True:
        try:
            user_text = input("\nyou> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            return
        if not user_text:
            continue
        if user_text in ("/exit", "/quit"):
            print("Bye!")
            return
        if user_text == "/reset":
            chat.reset()
            print("(conversation history cleared)")
            continue
        print("grok> ", end="", flush=True)
        try:
            chat.send_streaming(user_text)
        except ChatError as exc:
            print(f"\n[error] {exc}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Chat with Grok from your terminal (xAI API)."
    )
    parser.add_argument("--model", default=DEFAULT_MODEL,
                        help=f"Model name (default: {DEFAULT_MODEL})")
    parser.add_argument("--system", default=DEFAULT_SYSTEM_PROMPT,
                        help="System prompt for the session")
    parser.add_argument("--temperature", type=float, default=0.7,
                        help="Sampling temperature (default: 0.7)")
    parser.add_argument("--once", action="store_true",
                        help="Read a single prompt from stdin, print the reply, exit")
    parser.add_argument("--no-stream", action="store_true",
                        help="Disable streaming in interactive mode")
    args = parser.parse_args(argv)

    try:
        chat = GrokChat(
            api_key=os.environ.get("XAI_API_KEY", ""),
            model=args.model,
            system_prompt=args.system,
            temperature=args.temperature,
        )
    except ChatError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.once:
        prompt = sys.stdin.read().strip()
        if not prompt:
            print("error: no prompt received on stdin", file=sys.stderr)
            return 2
        try:
            print(chat.send(prompt))
        except ChatError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        return 0

    if args.no_stream:
        original = chat.send_streaming
        def non_streaming(text, out=sys.stdout):
            reply = chat.send(text)
            out.write(reply + "\n")
            return reply
        chat.send_streaming = non_streaming  # type: ignore[method-assign]
        _ = original
    repl(chat)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
