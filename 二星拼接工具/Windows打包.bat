@echo off
chcp 65001 >nul
title 二星拼接工具 - Windows打包
echo 正在检查 Python...
py -V
if errorlevel 1 (
  echo 未检测到 Python。请先安装 Python 3，并勾选 Add Python to PATH。
  pause
  exit /b 1
)
echo 正在安装 PyInstaller...
py -m pip install --upgrade pyinstaller
if errorlevel 1 (
  echo PyInstaller 安装失败。
  pause
  exit /b 1
)
echo 正在生成 Windows EXE...
py -m PyInstaller --noconfirm --clean --onefile --windowed --name "二星拼接工具" "二星拼接工具.py"
if errorlevel 1 (
  echo 打包失败，请检查错误信息。
  pause
  exit /b 1
)
echo.
echo 完成！EXE 位于 dist\二星拼接工具.exe
pause
