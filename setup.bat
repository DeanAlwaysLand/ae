@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
title Configuration du Shell de démarrage - NovaShell

set "REG_KEY=HKCU\Software\Microsoft\Windows NT\CurrentVersion\Winlogon"
set "SCRIPT_PATH=%~dp0main.py"

if not exist "%SCRIPT_PATH%" (
    set "SCRIPT_PATH=C:\Users\Utilisateur\Desktop\novashell\main.py"
)

:: Détection de pythonw.exe (sans fenêtre console) en ignorant l'alias WindowsApps
set "PYTHON_EXE="
for /f "delims=" %%I in ('where pythonw.exe 2^>nul') do (
    echo "%%I" | find /i "WindowsApps" >nul
    if errorlevel 1 (
        if not defined PYTHON_EXE set "PYTHON_EXE=%%I"
    )
)
if not defined PYTHON_EXE (
    for /f "delims=" %%I in ('where pythonw.exe 2^>nul') do (
        if not defined PYTHON_EXE set "PYTHON_EXE=%%I"
    )
)
if not defined PYTHON_EXE (
    for /f "delims=" %%I in ('where python.exe 2^>nul') do (
        if not defined PYTHON_EXE set "PYTHON_EXE=%%I"
    )
)

:MENU
cls
echo ====================================================================
echo   CHOIX DU SHELL DE DÉMARRAGE WINDOWS (PERSISTANT)
echo ====================================================================
echo.

reg query "%REG_KEY%" /v Shell >nul 2>&1
if %errorlevel%==0 (
    echo   Configuration actuelle : NovaShell ^(main.py^)
) else (
    echo   Configuration actuelle : Bureau Windows classique ^(explorer.exe^)
)
echo.
echo   [1] Démarrer sur NovaShell ^(main.py^) pour toutes les sessions
echo   [2] Démarrer sur le bureau Windows classique ^(explorer.exe^)
echo   [3] Quitter sans modifier
echo.
set /p "CHOICE=Votre choix (1, 2 ou 3) : "

if "%CHOICE%"=="1" goto SET_NOVASHELL
if "%CHOICE%"=="2" goto SET_WINDOWS
if "%CHOICE%"=="3" exit /b 0
goto MENU

:SET_NOVASHELL
if not defined PYTHON_EXE (
    echo.
    echo [ERREUR] Python est introuvable dans le PATH Windows.
    pause
    goto MENU
)
if not exist "%SCRIPT_PATH%" (
    echo.
    echo [ERREUR] Fichier introuvable : "%SCRIPT_PATH%"
    echo Placez ce fichier .bat dans le même dossier que main.py.
    pause
    goto MENU
)

set "SHELL_CMD=\"%PYTHON_EXE%\" \"%SCRIPT_PATH%\""
reg add "%REG_KEY%" /v Shell /t REG_SZ /d "%SHELL_CMD%" /f >nul

echo.
echo [OK] NovaShell est défini pour toutes vos prochaines sessions Windows.
echo      Exécutable : %PYTHON_EXE%
echo      Script     : %SCRIPT_PATH%
echo.
set /p "NOW=Basculer immédiatement sur NovaShell maintenant ? (O/N) : "
if /i "%NOW%"=="O" (
    taskkill /f /im explorer.exe >nul 2>&1
    start "" "%PYTHON_EXE%" "%SCRIPT_PATH%"
)
exit /b 0

:SET_WINDOWS
reg delete "%REG_KEY%" /v Shell /f >nul 2>&1
echo.
echo [OK] Le bureau Windows classique ^(explorer.exe^) est rétabli pour toutes les sessions.
tasklist /fi "imagename eq explorer.exe" | find /i "explorer.exe" >nul
if errorlevel 1 (
    start "" explorer.exe
)
echo.
pause
exit /b 0