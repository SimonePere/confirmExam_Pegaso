@echo off
title Monitor Esami Pegaso
echo ============================================
echo  MONITOR ESAMI PEGASO - Avvio in corso...
echo ============================================
echo.

REM Controlla se Python è installato
python --version >nul 2>&1
if errorlevel 1 (
    echo ERRORE: Python non trovato!
    echo Scarica Python da https://www.python.org/downloads/
    echo Assicurati di spuntare "Add Python to PATH" durante l'installazione.
    pause
    exit /b 1
)

REM Installa le librerie necessarie se non ci sono già
echo Installazione librerie necessarie...
pip install requests windows-toasts --quiet

echo.
echo Avvio monitoraggio...
echo Tieni questa finestra aperta. Se la chiudi, il monitoraggio si ferma.
echo.

REM Avvia lo script Python
python controlla_esami.py

echo.
echo Lo script si e' fermato.
pause
