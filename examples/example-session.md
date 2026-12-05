# Example session

```console
$ export XAI_API_KEY="xai-..."
$ python3 grok_chat.py --model grok-4

Connected to grok-4. Type /reset to start over, /exit to quit.

you> Write a haiku about autumn rain.
grok> Soft rain on rooftops,
whispers of a grey morning —
leaves let go, and drift.

you> Now make it sadder.
grok> Cold rain, empty street,
a window lit for no one —
the leaves fall alone.

you> /reset
(conversation history cleared)

you> /exit
Bye!
```

One-shot mode, handy in scripts:

```console
$ echo "Give me a one-line summary of the CAP theorem" | python3 grok_chat.py --once
A distributed system can only guarantee two of consistency, availability, and partition tolerance at the same time.
```
