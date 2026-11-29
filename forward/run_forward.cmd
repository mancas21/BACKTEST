@echo off
rem run_forward.cmd - hourly local forward paper cycle (no keys, no VPS, no orders)
rem Invoked by BacktestSystem_ForwardHourly. Rotates its own log.
cd /d "C:\Users\Lenovo\Documents\backtest-system"
set PY="C:\Users\Lenovo\AppData\Local\Programs\Python\Python312\python.exe"
if exist forward\forward_once.log for %%F in (forward\forward_once.log) do if %%~zF GTR 2000000 move /y forward\forward_once.log forward\forward_once.old >nul
echo === %date% %time% === >> forward\forward_once.log
%PY% -I code\forward_once.py >> forward\forward_once.log 2>&1
