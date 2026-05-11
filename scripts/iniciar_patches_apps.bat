@echo off
setlocal enabledelayedexpansion

echo ==========================================
echo       SELETOR DE APPS - HARNESS AGENT
echo ==========================================

REM Verificar privil?gios de administrador
net session >nul 2>&1   
if %errorLevel% neq 0 (
    echo [ERRO] Este script precisa de privil?gios de administrador.
    echo Por favor, execute como administrador.
    pause
    exit /b
)

set APP=%1

if "%APP%"=="" (
    echo Uso: %0 [sysava ^| ceti ^| media ^| all]
    echo.
    echo 1 - SysAva
    echo 2 - Planejador CETI
    echo 3 - Media HL
    echo 4 - SysAVA\data
    echo 5 - Todos
    set /p CHOICE="Escolha uma opcao (1-5): "
    if "!CHOICE!"=="1" set APP=sysava
    if "!CHOICE!"=="2" set APP=ceti
    if "!CHOICE!"=="3" set APP=media
    if "!CHOICE!"=="4" set APP=sysava_data
    if "!CHOICE!"=="5" set APP=all
)

if /i "%APP%"=="sysava" goto :sysava
if /i "%APP%"=="ceti" goto :ceti
if /i "%APP%"=="media" goto :media
if /i "%APP%"=="sysava_data" goto :sysava_data
if /i "%APP%"=="all" goto :all

echo [ERRO] Opcao invalida: %APP%
exit /b
:sysava
echo [OK] Iniciando SysAva...
start /D "D:\Florestan\Apps\SysAva" "" "run.bat"
if /i "%APP%" neq "all" goto :end

:ceti
echo [OK] Iniciando Planejador CETI...
start /D "B:\Raldir\Apps\planejador_ceti" "" "run.bat"
if /i "%APP%" neq "all" goto :end

:media
echo [OK] Iniciando Media HL...
start /D "B:\Local\Dev" "" "run.bat"
if /i "%APP%" neq "all" goto :end

:sysava_data
echo [OK] Iniciando SysAVA\data...
start /D "D:\Florestan\Apps\SysAva\data" "" "run.bat"

:all
goto :end

:end
echo.
echo Processo concluido!
timeout /t 3
exit /b
