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
    return {"Authorization": token, "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}

def get_guilds(token):
    r = requests.get(f"{API}/users/@me/guilds", headers=headers(token), timeout=15)
    if r.status_code != 200:
        print(f"{Fore.RED}[!] guilds fetch failed {r.status_code}")
        return []
    return r.json()

def get_members(token, guild_id):
    members = []
    after = "0"
    while True:
        r = requests.get(
            f"{API}/guilds/{guild_id}/members",
            headers=headers(token),
            params={"limit": 1000, "after": after},
            timeout=20,
        )
        if r.status_code == 403:
            print(f"{Fore.RED}[!] missing permission to list members (need SERVER MEMBERS INTENT / perms)")
            break
        if r.status_code != 200:
            print(f"{Fore.RED}[!] members fetch {r.status_code}")
            break
        batch = r.json()
        if not batch:
            break
        members.extend(batch)
        after = batch[-1]["user"]["id"]
        if len(batch) < 1000:
            break
        time.sleep(0.4)
    return members

def open_dm(token, user_id):
    r = requests.post(f"{API}/users/@me/channels", headers=headers(token), json={"recipient_id": user_id}, timeout=15)
    if r.status_code in (200, 201):
        return r.json().get("id")
    return None

def send_dm(token, channel_id, content):
    r = requests.post(
        f"{API}/channels/{channel_id}/messages",
        headers=headers(token),
        json={"content": content},
        timeout=15,
    )
    return r.status_code

def run():
    path = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))), "input", "discord-tokens.txt")
    tokens = extract_tokens(path)
    if not tokens:
        print(f"{Fore.RED}[!] no tokens in input/discord-tokens.txt")
        return
    selected = pick_tokens(tokens)
    if not selected:
        return
    token = selected[0]
    guilds = get_guilds(token)
    if not guilds:
        return
    print(f"\n{Fore.GREEN}Guilds:")
    for i, g in enumerate(guilds, 1):
        print(f"{Fore.RED}[{Fore.MAGENTA}{i}{Fore.RED}] {Fore.GREEN}{g.get('name')} {Fore.RED}({g.get('id')})")
    gi = input(f"\n{Fore.RED}[+] {Fore.GREEN}guild #: {Fore.RESET}").strip()
    if not gi.isdigit() or not (1 <= int(gi) <= len(guilds)):
        print(f"{Fore.RED}[!] invalid")
        return
    guild = guilds[int(gi) - 1]
    msg = input(f"{Fore.RED}[*] {Fore.GREEN}message to DM all members: {Fore.RESET}").strip()
    if not msg:
        print(f"{Fore.RED}[!] empty message")
        return
    delay = input(f"{Fore.RED}[*] {Fore.GREEN}delay seconds between DMs [1.5]: {Fore.RESET}").strip()
    delay = float(delay) if delay else 1.5
    print(f"{Fore.MAGENTA}[*] fetching members for {guild.get('name')}...")
    members = get_members(token, guild["id"])
    print(f"{Fore.GREEN}[+] {len(members)} members")
    ok = fail = skip = 0
    me = requests.get(f"{API}/users/@me", headers=headers(token), timeout=10)
    my_id = me.json().get("id") if me.status_code == 200 else None
    for m in members:
        u = m.get("user") or {}
        uid = u.get("id")
        if not uid or uid == my_id or u.get("bot"):
            skip += 1
            continue
        name = u.get("username", "?")
        ch = open_dm(token, uid)
        if not ch:
            print(f"{Fore.RED}[x] DM open fail {name}")
            fail += 1
            time.sleep(delay)
            continue
        code = send_dm(token, ch, msg)
        if code in (200, 201):
            print(f"{Fore.GREEN}[+] DM -> {name}")
            ok += 1
        else:
            print(f"{Fore.RED}[x] send {code} -> {name}")
            fail += 1
        time.sleep(delay)
    print(f"\n{Fore.MAGENTA}done — ok={ok} fail={fail} skip={skip}")
