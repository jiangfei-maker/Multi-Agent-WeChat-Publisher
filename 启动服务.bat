@echo off
chcp 65001 >nul
title 公众号工作流 - AI全自动写作系统
echo ========================================
echo   公众号工作流 - AI全自动写作系统
echo ========================================
echo.
echo 正在启动服务，请稍候...
echo.

cd /d "%~dp0"

call conda activate TraeAI 2>nul
if errorlevel 1 (
    echo 正在初始化 Python 环境...
)

streamlit run app.py --server.headless=true

pause
