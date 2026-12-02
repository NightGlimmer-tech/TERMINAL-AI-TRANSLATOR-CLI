@echo off
setlocal
set "HERE=%~dp0"
if exist "%HERE%server.cmd" (
  call "%HERE%server.cmd"
) else if exist "%USERPROFILE%\.aitrans\server.cmd" (
  call "%USERPROFILE%\.aitrans\server.cmd"
) else (
  echo Copy server.example.cmd to server.cmd and set AITRANS_HOST.
  exit /b 1
)
if "%AITRANS_HOST%"=="" (
  echo Set AITRANS_HOST in server.cmd
  exit /b 1
)
if "%AITRANS_USER%"=="" set "AITRANS_USER=root"
if "%AITRANS_PORT%"=="" set "AITRANS_PORT=22"
ssh -p %AITRANS_PORT% -o BatchMode=yes -o ConnectTimeout=20 -o StrictHostKeyChecking=accept-new %AITRANS_USER%@%AITRANS_HOST% aitrans %*
exit /b %ERRORLEVEL%
