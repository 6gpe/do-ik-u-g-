import time
import requests
from colorama import Fore, init
init(autoreset=True)

def extract_tokens(file_path):
    try:
        with open(file_path, 'r') as file:
            lines = file.readlines()
        return [line.strip() for line in lines if line.strip() and not line.strip().startswith('#') and 'Token' not in line and 'Must Be' not in line and 'Storage' not in line]
    except Exception as e:
        print(f"{Fore.RED}[!] Error reading tokens file: {e}")
        return []

def pick_tokens(tokens):
    print(f"\n{Fore.GREEN}Available Tokens: {Fore.RED}{len(tokens)}")
    for i, t in enumerate(tokens, 1):
        print(f"{Fore.RED}[{Fore.MAGENTA}{i}{Fore.RED}] {Fore.GREEN}{t[:40]}...")
    choice = input(f"\n{Fore.RED}[+] {Fore.GREEN}token # or 'A' for all: {Fore.RESET}").strip()
    if choice.lower() == 'a':
        return tokens
    if choice.isdigit() and 1 <= int(choice) <= len(tokens):
        return [tokens[int(choice) - 1]]
    print(f"{Fore.RED}[!] invalid")
    return []


API = "https://discord.com/api/v9"

def headers(token):
    return {"Authorization": token, "Content-Type": "application/json"}

def run():
    path = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))), "input", "discord-tokens.txt")
    tokens = extract_tokens(path)
    if not tokens:
        print(f"{Fore.RED}[!] no tokens in input/discord-tokens.txt")
        return
    selected = pick_tokens(tokens)
    if not selected:
        return
    nick = input(f"{Fore.RED}[*] {Fore.GREEN}new nickname (empty = reset): {Fore.RESET}")
    for token in selected:
        r = requests.get(f"{API}/users/@me/guilds", headers=headers(token), timeout=15)
        if r.status_code != 200:
            print(f"{Fore.RED}[!] guilds {r.status_code}")
            continue
        for g in r.json():
            body = {"nick": nick}
            pr = requests.patch(
                f"{API}/guilds/{g['id']}/members/@me",
                headers=headers(token),
                json=body,
                timeout=15,
            )
            tag = g.get("name")
            if pr.status_code in (200, 204):
                print(f"{Fore.GREEN}[+] nick set on {tag}")
            else:
                print(f"{Fore.RED}[x] {pr.status_code} {tag}")
            time.sleep(0.6)
    print(f"{Fore.MAGENTA}done")
