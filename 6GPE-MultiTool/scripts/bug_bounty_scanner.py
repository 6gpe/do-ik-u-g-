import socket
import ssl
import re
import requests
from urllib.parse import urlparse, urljoin
from colorama import Fore, init
init(autoreset=True)

COMMON_PATHS = [
    "/", "/robots.txt", "/sitemap.xml", "/.well-known/security.txt",
    "/admin", "/login", "/api", "/api/v1", "/graphql", "/swagger",
    "/swagger-ui", "/swagger.json", "/openapi.json", "/docs",
    "/.git/HEAD", "/.env", "/backup", "/wp-login.php", "/server-status",
    "/actuator", "/actuator/health", "/console", "/phpinfo.php",
]

SEC_HEADERS = [
    "content-security-policy", "strict-transport-security",
    "x-frame-options", "x-content-type-options", "referrer-policy",
    "permissions-policy", "cross-origin-opener-policy",
]

def normalize(url):
    if not url.startswith("http"):
        url = "https://" + url
    return url.rstrip("/")

def probe(url, timeout=8):
    try:
        r = requests.get(url, timeout=timeout, allow_redirects=True, verify=False,
                         headers={"User-Agent": "6GPE-BugBounty/1.0"})
        return r
    except Exception as e:
        return None

def tls_info(host):
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=6) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                cert = ssock.getpeercert()
                return {
                    "version": ssock.version(),
                    "subject": dict(x[0] for x in cert.get("subject", [])),
                    "issuer": dict(x[0] for x in cert.get("issuer", [])),
                    "notAfter": cert.get("notAfter"),
                }
    except Exception as e:
        return {"error": str(e)}

def run():
    # silence insecure warn
    try:
        requests.packages.urllib3.disable_warnings()
    except Exception:
        pass
    target = input(f"{Fore.RED}[*] {Fore.GREEN}target domain/url: {Fore.RESET}").strip()
    if not target:
        print(f"{Fore.RED}[!] empty")
        return
    base = normalize(target)
    host = urlparse(base).hostname or target
    print(f"\n{Fore.MAGENTA}=== 6GPE Bug Bounty Surface Map ===")
    print(f"{Fore.GREEN}target: {Fore.RED}{base}")

    # DNS
    try:
        ips = socket.getaddrinfo(host, None)
        addrs = sorted({i[4][0] for i in ips})
        print(f"{Fore.GREEN}[+] DNS: {Fore.RED}{', '.join(addrs)}")
    except Exception as e:
        print(f"{Fore.RED}[!] DNS fail: {e}")

    # TLS
    print(f"{Fore.MAGENTA}[*] TLS...")
    ti = tls_info(host)
    if "error" in ti:
        print(f"{Fore.RED}[!] TLS: {ti['error']}")
    else:
        print(f"{Fore.GREEN}[+] {ti.get('version')}  CN={ti.get('subject', {}).get('commonName')}  issuer={ti.get('issuer', {}).get('commonName')}  exp={ti.get('notAfter')}")

    # base response + security headers
    print(f"{Fore.MAGENTA}[*] base response...")
    r = probe(base)
    if r is None:
        print(f"{Fore.RED}[!] no response")
    else:
        print(f"{Fore.GREEN}[+] HTTP {r.status_code}  server={r.headers.get('Server', '?')}  len={len(r.content)}")
        missing = [h for h in SEC_HEADERS if h not in {k.lower() for k in r.headers}]
        present = [h for h in SEC_HEADERS if h in {k.lower() for k in r.headers}]
        print(f"{Fore.GREEN}[+] sec headers present: {Fore.RED}{', '.join(present) or 'none'}")
        print(f"{Fore.RED}[!] sec headers missing: {Fore.YELLOW}{', '.join(missing) or 'none'}")

    # path probe
    print(f"\n{Fore.MAGENTA}[*] path probe ({len(COMMON_PATHS)} paths)...")
    hits = []
    for path in COMMON_PATHS:
        url = urljoin(base + "/", path.lstrip("/")) if path != "/" else base + "/"
        # fix join for rooted paths
        url = base + path if path.startswith("/") else urljoin(base + "/", path)
        try:
            rr = requests.get(url, timeout=6, allow_redirects=False, verify=False,
                              headers={"User-Agent": "6GPE-BugBounty/1.0"})
            code = rr.status_code
            if code < 400 or code in (401, 403):
                loc = rr.headers.get("Location", "")
                print(f"{Fore.GREEN}[{code}] {path}  {Fore.YELLOW}{loc}")
                hits.append((code, path, loc))
        except Exception:
            pass
    print(f"\n{Fore.MAGENTA}=== summary: {len(hits)} interesting paths ===")
    for code, path, loc in hits:
        print(f"  {code}  {path}  {loc}")
    print(f"{Fore.LIGHTGREEN_EX}[*] manual follow-up: check auth bypass on 401/403, secrets in /.env /.git, IDOR on /api")
