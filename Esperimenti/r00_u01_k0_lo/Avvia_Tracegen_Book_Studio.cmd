@echo off
setlocal
cd /d "%~dp0"
echo TRACEGEN Book Studio — preparazione dati e avvio locale
python architecture\page_diversity_limits.py
if errorlevel 1 goto :err
python architecture\synthesize_diverse_pages.py
if errorlevel 1 goto :err
python book_studio\compile_studio_bundle.py
if errorlevel 1 goto :err
echo.
echo Avvio server locale sulla porta 8766 (solo questo PC)...
echo Nota: 8765 puo essere gia usata da altre app Windows.
start "TracegenBookStudio" cmd /c "python -m http.server 8766 --bind 127.0.0.1"
timeout /t 2 /nobreak >nul
start "" "http://127.0.0.1:8766/book_studio/"
echo.
echo Book Studio aperto nel browser.
echo Per chiudere il server: chiudi la finestra TracegenBookStudio.
echo.
pause
goto :eof
:err
echo Errore nella preparazione dei dati.
pause
exit /b 1
