@echo off
set "CUR_DIR=%~dp0"
cd /d "%CUR_DIR%"

:MENU
cls
echo ====================================================
echo           HARNESS AI - BOOTLOADER MENU
echo ====================================================
echo [1] Iniciar Agente (Interface Desktop - Tkinter)
echo [2] Iniciar Agente (Interface Web - NiceGUI)
echo [3] Listar Arquivos do Projeto (Pre-Load Context)
echo [4] Listar Skills Prontas
echo [5] Limpar Cache de Chats e Temporarios
echo [6] Sair
echo ====================================================
set "opt="
set /p opt="Escolha uma opcao: "

if "%opt%"=="1" goto RUN_AGENT_TKINTER
if "%opt%"=="2" goto RUN_AGENT_NICEGUI
if "%opt%"=="3" goto LIST_FILES
if "%opt%"=="4" goto LIST_SKILLS
if "%opt%"=="5" goto CLEAR_CACHE
if "%opt%"=="6" exit

echo Opcao invalida, tente novamente.
pause
goto MENU

:LIST_FILES
echo.
echo --- ARQUIVOS DO PROJETO ---
dir /b /s | findstr /v "\.venv \.git __pycache__ \.pytest_cache"
echo.
pause
goto MENU

:LIST_SKILLS
echo.
echo --- SKILLS PRONTAS ---
if exist scripts\skills\*.py (
    dir /b scripts\skills\*.py
) else (
    echo Nenhuma skill encontrada em scripts\skills\
)
echo.
pause
goto MENU

:CLEAR_CACHE
echo.
echo --- Limpeza de Cache ---
echo Apagando diretorios de cache Python...
for /d /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"
for /d /r . %%d in (.pytest_cache) do @if exist "%%d" rd /s /q "%%d"
echo Apagando arquivos na pasta chats...
if exist chats\ (
    del /q chats\*.* 2>nul
)
echo Cache limpo com sucesso!
echo.
pause
goto MENU

:RUN_AGENT_TKINTER
echo.
echo Iniciando ambiente do Agente (Interface Desktop) em nova janela...
if exist .venv (
  start "Harness AI - Agente Tkinter" cmd /c ".venv\Scripts\python src\main.py & pause"
) else (
  start "Harness AI - Agente Tkinter" cmd /c "python src\main.py & pause"
)
goto MENU

:RUN_AGENT_NICEGUI
echo.
echo Iniciando ambiente do Agente (Interface Web) em nova janela...
echo Certifique-se de acessar http://localhost:8080 no seu navegador!
if exist .venv (
  start "Harness AI - Agente NiceGUI" cmd /c ".venv\Scripts\python -m src.ui_nice.app & pause"
) else (
  start "Harness AI - Agente NiceGUI" cmd /c "python -m src.ui_nice.app & pause"
)
goto MENU