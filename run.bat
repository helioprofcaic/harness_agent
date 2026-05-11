@echo off
echo ===================================================
echo =           Harness Agent - Inicializador         =
echo ===================================================

IF NOT EXIST ".venv" (
    echo Criando ambiente virtual venv...
    python -m venv .venv
)

echo Ativando ambiente virtual...
call .venv\Scripts\activate.bat

echo Atualizando pip e instalando dependencias...
python -m pip install --upgrade pip >nul 2>&1
pip install -r requirements.txt

echo.
echo ===================================================
echo = Iniciando o sistema...                            =
echo ===================================================
python -m src.main
pause
