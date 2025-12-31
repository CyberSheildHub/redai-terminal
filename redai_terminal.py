import os
import sys
import subprocess
import re
import tempfile
from typing import List, Dict, Optional, Tuple
from datetime import datetime

import requests
from cryptography.fernet import Fernet
from openai import OpenAI

# ============================================================
# RedAI Terminal v2.4 FINAL
# Built by James Godspower — Cybershield Hub Team
# https://www.cybersheildhub.org
# ============================================================

APP_NAME = "RedAI Terminal"
VERSION = "v2.4"
DEVELOPER = "James Godspower"
ORG = "Cybershield Hub Team"
WEBSITE = "https://www.cybersheildhub.org"

# ===================== OPENAI =====================
FERNET_KEY = 
ENCRYPTED_OPENAI_KEY = 

OPENAI_MODEL = "gpt-4o-mini"

# ===================== SERPAPI =====================
SERPAPI_KEY = 
# ============================================================
class Secrets:
    @staticmethod
    def openai_key():
        return Fernet(FERNET_KEY).decrypt(ENCRYPTED_OPENAI_KEY).decode()

# ============================================================
class RedAITerminal:
    def __init__(self):
        self.width = 100
        self.history: List[Dict[str, str]] = []
        self.client = OpenAI(api_key=Secrets.openai_key())

    # ---------------- UI ----------------
    def line(self, c="-"): return c * self.width

    def header(self):
        print("\n" + self.line("="))
        print(f"{APP_NAME} {VERSION}".center(self.width))
        print(f"Built by {DEVELOPER} — {ORG}".center(self.width))
        print(WEBSITE.center(self.width))
        print(self.line("="))
        print("Natural language | search | launch | write code | exit\n")

    def print_user(self, m):
        print(self.line("-"))
        print("You>".rjust(self.width - 2))
        print(m.rjust(self.width - 2))
        print()

    def print_ai(self, m):
        print(self.line("-"))
        print("AI> RedAI:")
        for l in str(m).splitlines():
            print("  " + l)
        print()

    # ---------------- Search ----------------
    def web_search(self, query: str) -> str:
        r = requests.get(
            "https://serpapi.com/search",
            params={
                "engine": "google",
                "q": query,
                "api_key": SERPAPI_KEY,
                "hl": "en"
            },
            timeout=15
        )
        data = r.json()
        results = data.get("organic_results", [])[:5]
        if not results:
            return "No results found."

        return "\n".join(
            f"{i+1}. {r['title']}\n   {r['link']}"
            for i, r in enumerate(results)
        )

    # ---------------- Editor Writing ----------------
    def write_and_open(self, prompt: str) -> str:
        resp = self.client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "Generate clean production-ready code only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=900
        )

        code = resp.choices[0].message.content
        path = os.path.join(tempfile.gettempdir(), "redai_generated.py")

        with open(path, "w", encoding="utf-8") as f:
            f.write(code)

        subprocess.Popen(["code", path], shell=True)
        return f"✅ Code written and opened in VS Code:\n{path}"

    # ---------------- Auto Detection ----------------
    def auto_detect(self, text: str) -> Optional[str]:
        t = text.lower()

        if any(x in t for x in ["today", "latest", "current", "now"]):
            return self.web_search(text)

        if t.startswith(("search ", "google ", "find ")):
            return self.web_search(text.split(" ", 1)[1])

        if t.startswith(("open ", "launch ")):
            return self.launch_app(text.split(" ", 1)[1])

        if t.startswith(("write ", "create ")):
            return self.write_and_open(text)

        return None

    # ---------------- Launch ----------------
    def launch_app(self, app):
        apps = {
            "vscode": "code",
            "vs code": "code",
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "chrome": "chrome.exe"
        }
        subprocess.Popen(apps.get(app, app), shell=True)
        return f"✅ Launched {app}"

    # ---------------- Chat ----------------
    def chat(self, text):
        auto = self.auto_detect(text)
        if auto:
            return auto

        msgs = [{"role": "system", "content": f"You are RedAI by {DEVELOPER} ({ORG})."}]
        msgs += self.history + [{"role": "user", "content": text}]

        r = self.client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=msgs,
            max_tokens=600
        )
        reply = r.choices[0].message.content
        self.history.append({"role": "user", "content": text})
        self.history.append({"role": "assistant", "content": reply})
        return reply

    # ---------------- Run ----------------
    def run(self):
        self.header()
        self.print_ai("🔥 Ready. Try: search AI news | write python script and open")

        while True:
            u = input("You> ").strip()
            if u.lower() == "exit":
                break
            self.print_user(u)
            self.print_ai(self.chat(u))


def main():
    RedAITerminal().run()


if __name__ == "__main__":
    main()
