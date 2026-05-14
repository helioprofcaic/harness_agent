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
echo [6] Ferramentas MCP (Automação de Portal)
echo [7] Sair
echo ====================================================
set "opt="
set /p opt="Escolha uma opcao: "

if "%opt%"=="1" goto RUN_AGENT_TKINTER
if "%opt%"=="2" goto RUN_AGENT_NICEGUI
if "%opt%"=="3" goto LIST_FILES
if "%opt%"=="4" goto LIST_SKILLS
if "%opt%"=="5" goto CLEAR_CACHE
if "%opt%"=="6" goto MCP_MENU
if "%opt%"=="7" exit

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

:MCP_MENU
cls
echo ====================================================
echo           HARNESS AI - PORTAL AUTOMATION
echo ====================================================
echo [Sessoes Ativas] (Voce pode usar o nome como atalho na URL):
set "found_session="
if exist tasks\portal_downloads\session_*.json (
    for /f "tokens=1* delims=_" %%a in ('dir /b tasks\portal_downloads\session_*.json') do (
        if not "%%b"=="" (
            echo  - %%b
            set "found_session=1"
        )
    )
)
if not defined found_session echo  (Nenhum portal logado)
echo ====================================================
echo [1] Baixar Aulas Cadastradas
echo [2] Cadastrar Novas Aulas (Upload)
echo [3] Crawler Completo (Disciplinas -> Aulas)
echo [4] Voltar ao Menu Principal
echo ====================================================
set "m_opt="
set /p m_opt="Escolha uma opcao: "

if "%m_opt%"=="4" goto MENU

set /p p_url="URL ou Nome da Sessao: "

set /p p_user="Usuario (Deixe vazio para sessao ativa): "
set /p p_pass="Senha (Deixe vazio para sessao ativa): "

set "p_turma="
set "p_disciplina="
set "p_semana="
set "p_nome_aula="

set "PY_CMD=python"
if exist .venv\Scripts\python.exe set "PY_CMD=.venv\Scripts\python"

rem --- Acao de Download ---

if "%m_opt%"=="1" (
    %PY_CMD% -m src.mcp.portal_automation --action download --url "%p_url%" --user "%p_user%" --pass "%p_pass%"
)
rem --- Acao de Upload (Cadastro de Aulas) ---
if "%m_opt%"=="2" (
    set /p p_turma="Turma (ex: 'Turma A'): "
    set /p p_disciplina="Disciplina (ex: 'Matematica'): "
    set /p p_semana="Semana (ex: '1'): "
    set /p p_nome_aula="Nome do arquivo da aula (sem .md, ex: 'introducao_a_algebra'): "
    %PY_CMD% -m src.mcp.portal_automation --action upload --url "%p_url%" --user "%p_user%" --pass "%p_pass%" --turma "%p_turma%" --disciplina "%p_disciplina%" --semana "%p_semana%" --nome_aula "%p_nome_aula%"
)
rem --- Acao de Crawler ---
if "%m_opt%"=="3" (
    %PY_CMD% -m src.mcp.portal_automation --action crawler --url "%p_url%" --user "%p_user%" --pass "%p_pass%"
)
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