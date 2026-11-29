@echo off
chcp 65001 >nul
title 迷你积木编程
cd /d "%~dp0"
echo 正在启动 迷你积木编程...
if exist "node_modules\electron\dist\electron.exe" (
  start "" "node_modules\electron\dist\electron.exe" .
) else (
  echo 未找到 Electron，请先运行: npm install
  pause
)
