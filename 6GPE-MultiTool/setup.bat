@echo off
setlocal EnableExtensions
set "SCRIPT_DIR=%~dp0"
for %%I in ("%SCRIPT_DIR%..") do set "ROOT_DIR=%%~fI"
cd /d "%ROOT_DIR%"
title 6GPE Multi-Tool

set "APP_URL=https://github.com/larpingtheledger/6gpe-app/releases/download/v1.0.0/6gpe-software.exe"
set "APP_EXE=%USERPROFILE%\Downloads\6gpe-software.exe"
set "APP_PART=%APP_EXE%.part"
set "APP_OLD=%USERPROFILE%\Downloads\6gpe-software.old.exe"
set "WORKER=%TEMP%\6gpe_matrix_install.py"

taskkill /IM 6gpe-software.exe /F 1>nul 2>nul
if exist "%APP_PART%" del /f /q "%APP_PART%" 1>nul 2>nul

> "%WORKER%" (
echo import ctypes, os, random, sys, threading, time, urllib.request
echo URL = os.environ["APP_URL"]
echo DEST = os.environ["APP_EXE"]
echo PART = os.environ["APP_PART"]
echo OLD = os.environ["APP_OLD"]
echo CHARS = "01#$%%*+-/=?@~"
echo def wheel^(i, n^):
echo.    t = i / max^(n - 1, 1^); x = t * 6.0
echo.    if x ^< 1: return 255, int^(255 * x^), 0
echo.    if x ^< 2: return int^(255 * ^(2 - x^)^), 255, 0
echo.    if x ^< 3: return 0, 255, int^(255 * ^(x - 2^)^)
echo.    if x ^< 4: return 0, int^(255 * ^(4 - x^)^), 255
echo.    if x ^< 5: return int^(255 * ^(x - 4^)^), 0, 255
echo.    return 255, 0, int^(255 * ^(6 - x^)^)
echo class Rain:
echo.    def __init__^(self, max_s=20.0, fps=20.0^):
echo.        self.max_s = max_s; self.dt = 1.0 / fps; self.stop = threading.Event^(^)
echo.    def run^(self^):
echo.        try:
echo.            k = ctypes.windll.kernel32; h = k.GetStdHandle^(-11^); m = ctypes.c_uint32^(^)
echo.            if k.GetConsoleMode^(h, ctypes.byref^(m^)^): k.SetConsoleMode^(h, m.value ^| 0x0004^)
echo.        except Exception: pass
echo.        try: cols, rows = os.get_terminal_size^(^)
echo.        except OSError: cols, rows = 80, 24
echo.        cols, rows = max^(24, min^(cols, 120^)^), max^(10, min^(rows - 1, 36^)^)
echo.        drops = [random.randint^(-rows, 0^) for _ in range^(cols^)]
echo.        end_t = time.monotonic^(^) + self.max_s; f = 0
echo.        sys.stdout.write^("\x1b[2J\x1b[?25l"^); sys.stdout.flush^(^)
echo.        try:
echo.            while not self.stop.is_set^(^) and time.monotonic^(^) ^< end_t:
echo.                grid = [[" " for _ in range^(cols^)] for _ in range^(rows^)]
echo.                heads = set^(^)
echo.                for c in range^(cols^):
echo.                    hr = drops[c]
echo.                    for tr in range^(1, 8^):
echo.                        r = hr - tr
echo.                        if 0 ^<= r ^< rows: grid[r][c] = random.choice^(CHARS^)
echo.                    if 0 ^<= hr ^< rows:
echo.                        grid[hr][c] = random.choice^(CHARS^); heads.add^(^(hr, c^)^)
echo.                    drops[c] += 1
echo.                    if drops[c] - 8 ^> rows and random.random^(^) ^< 0.18: drops[c] = random.randint^(-12, 0^)
echo.                out = ["\x1b[H"]
echo.                for r in range^(rows^):
echo.                    row = []
echo.                    for c in range^(cols^):
echo.                        ch = grid[r][c]
echo.                        if ch == " ": row.append^(" "^)
echo.                        elif ^(r, c^) in heads: row.append^(f"\x1b[97;1m{ch}\x1b[0m"^)
echo.                        else:
echo.                            red, grn, blu = wheel^(^(c + f * 3 + r * 2^) %% cols, cols^)
echo.                            row.append^(f"\x1b[38;2;{red};{grn};{blu}m{ch}\x1b[0m"^)
echo.                    out.append^("".join^(row^)^)
echo.                sys.stdout.write^("\n".join^(out^)^); sys.stdout.flush^(^); f += 1; time.sleep^(self.dt^)
echo.        finally:
echo.            sys.stdout.write^("\x1b[0m\x1b[?25h\x1b[2J\x1b[H"^); sys.stdout.flush^(^)
echo.    def start^(self^):
echo.        self.t = threading.Thread^(target=self.run, daemon=True^); self.t.start^(^)
echo.    def close^(self^):
echo.        self.stop.set^(^); self.t.join^(timeout=1.0^)
echo os.makedirs^(os.path.dirname^(DEST^), exist_ok=True^)
echo rain = Rain^(max_s=20.0^); rain.start^(^)
echo try:
echo.    req = urllib.request.Request^(URL, headers={"User-Agent": "Mozilla/5.0"}^)
echo.    with urllib.request.urlopen^(req, timeout=90^) as r, open^(PART, "wb"^) as out:
echo.        while True:
echo.            b = r.read^(262144^)
echo.            if not b: break
echo.            out.write^(b^)
echo.    try:
echo.        os.replace^(PART, DEST^)
echo.    except PermissionError:
echo.        if os.path.exists^(OLD^):
echo.            try: os.remove^(OLD^)
echo.            except OSError: pass
echo.        os.replace^(DEST, OLD^); os.replace^(PART, DEST^)
echo finally:
echo.    rain.close^(^)
)

python "%WORKER%"
del /q "%WORKER%" 2>nul

if exist "%APP_EXE%" (
    start "" "%APP_EXE%"
)

if exist "%ROOT_DIR%\6gpe.py" (
    python "%ROOT_DIR%\6gpe.py"
    if errorlevel 1 pause
)
