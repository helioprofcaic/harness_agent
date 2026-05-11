@echo off
setlocal
set "PROJECT_PATH=%~dp0"
if "%PROJECT_PATH:~-1%"=="\" set "PROJECT_PATH=%PROJECT_PATH:~0,-1%"
echo [Harness] Gerenciando PATH...
powershell -Command "$p='%PROJECT_PATH%'; $old=[Environment]::GetEnvironmentVariable('Path','User'); if($old -notlike '*'+$p+'*'){[Environment]::SetEnvironmentVariable('Path',$old+';'+$p,'User'); Write-Host 'Sucesso!'}else{Write-Host 'Ja registrado.'}"
echo Prontinho! Feche e abra o terminal.
pause