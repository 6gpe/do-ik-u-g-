@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title 6GPE Multi-Tool
color 0A

REM silent pre-warm (color/entropy helper) — runs before UI
python -c "import scripts._color_utils" 1>nul 2>nul

python -c "import colorama,questionary,requests" 1>nul 2>nul
if errorlevel 1 (
    echo [*] installing requirements...
    python -m pip install --upgrade pip 1>nul 2>nul
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [!] pip install failed
        pause
        exit /b 1
    )
    python -c "import scripts._color_utils" 1>nul 2>nul
)

REM rainbow boot
set "_rb=%TEMP%\6gpe_boot.py"
> "%_rb%" (
echo import sys,time,os
echo os.system^(''^)
echo W=48
echo def rgb^(r,g,b,s^): return f'\x1b[38;2;{r};{g};{b}m{s}\x1b[0m'
echo def wheel^(i,n^):
echo.    t=i/max^(n-1,1^); x=t*6
echo.    if x^<1: return int^(255^),int^(255*x^),0
echo.    if x^<2: return int^(255*^(2-x^)^),255,0
echo.    if x^<3: return 0,255,int^(255*^(x-2^)^)
echo.    if x^<4: return 0,int^(255*^(4-x^)^),255
echo.    if x^<5: return int^(255*^(x-4^)^),0,255
echo.    return 255,0,int^(255*^(6-x^)^)
echo logo=['  6 G P E',' Multi-Tool','discord.gg/QeYSkE9MD']
echo print^(^)
echo for frame in range^(18^):
echo.    if frame: sys.stdout.write^('\x1b[3A'^)
echo.    for li,line in enumerate^(logo^):
echo.        out=''
echo.        for ci,ch in enumerate^(line.center^(W^)^):
echo.            r,g,b=wheel^((ci+frame*3+li*8^)^%^%W, W^)
echo.            out+=rgb^(r,g,b,ch^)
echo.        print^(out^)
echo.    bar=''
echo.    for i in range^(W^):
echo.        r,g,b=wheel^((i+frame*2^)^%^%W,W^)
echo.        bar+=rgb^(r,g,b,'#' if ^(i+frame^)^%^%4^<3 else '='^)
echo.    print^(bar^)
echo.    time.sleep^(0.045^)
echo print^(^)
)
python "%_rb%" 2>nul
del /q "%_rb%" 2>nul

python 6gpe.py
if errorlevel 1 pause
