@echo off
rem Build automatique : tests, compilation et validation des editions, puis installeur .exe dans dist\
cd /d %~dp0
.venv\Scripts\python.exe tools\package.py
pause
