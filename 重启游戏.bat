@echo off
rem 双击等价：把自身窗口藏起来，转到后台实例执行（--silent）。
rem 这一步放在最前面，尽量缩短 cmd 窗口闪现的时间。
if /i "%~1"=="--silent" goto MAIN
if /i "%~1"=="stop" goto STOP
where mshta >nul 2>&1
if errorlevel 1 goto MAIN
mshta vbscript:CreateObject("WScript.Shell").Run("""%~f0"" --silent",0)(window.close)
exit /b 0

rem ============ 用法 ============
rem   双击 / 重启游戏.vbs   重启服务并打开游戏（无任何窗口）
rem   重启游戏.bat stop     停止后台服务（在当前窗口执行）
:MAIN
chcp 936 >nul
setlocal
title 赵云与阿斗 - 重启游戏
cd /d "%~dp0"
set "PORT=4178"
set "ENTRY=http://127.0.0.1:%PORT%/original-logic-probe/"
set "BASE=%~dp0"
set "SRVLOG=%BASE%.server.log"
set "PIDFILE=%BASE%.server.pid"

set "PY="
set "PYW="
set "PYARG=-m http.server %PORT% --bind 127.0.0.1"

for /f "delims=" %%P in ('where pythonw 2^>nul') do if not defined PYW set "PYW=%%P"
if not defined PYW for /f "delims=" %%P in ('where pyw 2^>nul') do if not defined PYW set "PYW=%%P"
if not defined PYW goto NOPY
echo %PYW% | findstr /i /e "pyw.exe" >nul 2>&1
if not errorlevel 1 set "PYARG=-3 %PYARG%"

for /f "delims=" %%P in ('where python 2^>nul') do if not defined PY set "PY=%%P"
if not defined PY for /f "delims=" %%P in ('where py 2^>nul') do if not defined PY set "PY=%%P"

call :KILLPORT

rem 用无控制台的 pythonw 起服务；stdout 丢弃、stderr 写日志（http.server 的访问日志走 stderr）。
powershell -NoProfile -Command "$p = Start-Process -FilePath '%PYW%' -ArgumentList '%PYARG%' -WorkingDirectory '%BASE%' -WindowStyle Hidden -RedirectStandardOutput 'NUL' -RedirectStandardError '%SRVLOG%' -PassThru; if ($p) { $p.Id | Set-Content -Encoding ASCII '%PIDFILE%' }" >nul 2>&1

where curl >nul 2>&1
if errorlevel 1 goto SLOWOPEN

set /a N=0
:WAIT
curl -s -o nul --max-time 2 "%ENTRY%" >nul 2>&1
if not errorlevel 1 goto OPEN
set /a N+=1
if %N% GEQ 30 goto TIMEOUT
call :SLEEP 1
goto WAIT

:SLOWOPEN
call :SLEEP 3

:OPEN
rem 系统默认浏览器是联想 SLBrowser，WebGL 游戏在里面经常打不开。
rem 优先用 Edge 或 Chrome；都没有时才退回系统默认。
set "BROWSER="
for %%B in ("%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe" "%ProgramFiles%\Microsoft\Edge\Application\msedge.exe" "%ProgramFiles%\Google\Chrome\Application\chrome.exe" "%LocalAppData%\Google\Chrome\Application\chrome.exe") do if not defined BROWSER if exist %%B set "BROWSER=%%~B"
if defined BROWSER (
    start "" "%BROWSER%" --new-window "%ENTRY%"
) else (
    start "" "%ENTRY%"
)
exit /b 0

rem ============ 失败提示 ============
:NOPY
call :POPUP "没找到 Python。请先安装 Python 3 并加入 PATH，然后再双击本脚本。"
exit /b 1

:TIMEOUT
call :POPUP "服务在 30 秒内没能启动。可能端口 %PORT% 被其它程序占用，或 Python 环境异常。排查日志：%SRVLOG%"
exit /b 1

rem ============ 停止服务（有窗口，可看输出）============
:STOP
chcp 936 >nul
setlocal
title 赵云与阿斗 - 停止服务
cd /d "%~dp0"
set "PORT=4178"
set "BASE=%~dp0"
set "PIDFILE=%BASE%.server.pid"
echo 正在停止 %PORT% 端口的服务...
call :KILLPORT
if exist "%PIDFILE%" del "%PIDFILE%" >nul 2>&1
echo 完成。
call :SLEEP 2
exit /b 0

rem ============ 工具函数 ============
:KILLPORT
set "OLD="
if exist "%PIDFILE%" set /p OLD=<"%PIDFILE%"
if defined OLD taskkill /f /pid %OLD% >nul 2>&1
set "KILLED=0"
for /f "tokens=5" %%P in ('netstat -ano ^| findstr /r /c:":%PORT% .*LISTENING"') do call :KILLONE %%P
if "%KILLED%"=="0" echo       端口空闲，没有需要停止的进程。
exit /b 0

:KILLONE
taskkill /f /pid %1 >nul 2>&1
if errorlevel 1 exit /b 0
echo       已结束进程 PID %1
set "KILLED=1"
exit /b 0

:POPUP
where mshta >nul 2>&1
if errorlevel 1 goto POPUPTEXT
mshta vbscript:CreateObject("WScript.Shell").Popup("~1",60,"赵云与阿斗 - 重启游戏",48)(window.close)
exit /b 0
:POPUPTEXT
echo %~1
pause
exit /b 0

:SLEEP
ping -n %1 127.0.0.1 >nul 2>&1
exit /b 0
