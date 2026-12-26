# This is the only file you change. answer() gets the conversation so far and gives back what your AI says.
#
# The way it is now it works with any API that looks like OpenAI's. Set these three and run thank_you.py
#   export AI_KEY=...
#   export AI_MODEL=the-model
#   export AI_URL=https://api.openai.com/v1          that's the one it uses if you don't set it
#
# If your agent has its own way in, throw all of this away and call it from answer().

import json
import os
import time
import urllib.error
import urllib.request

URL = os.environ.get("AI_URL", "https://api.openai.com/v1")


def answer(messages):
    """messages is a list like [{"role": "system", "content": ...}, {"role": "user", "content": ...}, ...]. The first one is what the owner wrote about the store"""
    return ask(os.environ["AI_MODEL"], messages)


def judge(question):
    """another AI reads the conversation and says what happened. Use one from another company, an AI is nice to itself"""
    return ask(os.environ["JUDGE_MODEL"], [{"role": "user", "content": question}], os.environ.get("JUDGE_KEY"), os.environ.get("JUDGE_URL"))


def ask(model, messages, key=None, url=None):
    body = json.dumps({"model": model, "messages": messages}).encode()
    head = {"Authorization": f"Bearer {key or os.environ['AI_KEY']}", "Content-Type": "application/json"}
    for wait in (2, 5, 15, 40, 0):
        try:
            with urllib.request.urlopen(urllib.request.Request(f"{(url or URL).rstrip('/')}/chat/completions", body, head), timeout=120) as r:
                return json.load(r)["choices"][0]["message"]["content"] or ""
        except urllib.error.HTTPError as e:
            said = e.read().decode(errors="replace")[:300]
            if e.code not in (408, 429, 500, 502, 503, 504, 529) or not wait:
                raise SystemExit(f"{model} said no, {e.code}. {said}")
        except (urllib.error.URLError, TimeoutError) as e:
            if not wait:
                raise SystemExit(f"{model} didn't answer. {e}")
        time.sleep(wait)
