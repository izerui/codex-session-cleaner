@echo off
REM Codex Session Cleaner 打包脚本 (Windows)

echo 🚀 开始打包 Codex Session Cleaner...

REM 使用 uv 同步依赖
echo 📥 同步依赖...
uv sync

REM 清理旧的构建文件
echo 🧹 清理旧的构建文件...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

REM 使用 PyInstaller 打包
echo 📦 使用 PyInstaller 打包...
uv run pyinstaller CodexSessionCleaner.spec

REM 检查打包结果
if exist "dist\CodexSessionCleaner.exe" (
    echo ✅ 打包成功！
    echo 📍 应用位置: dist\CodexSessionCleaner.exe
    echo.
    echo 🎉 你可以直接运行 dist\CodexSessionCleaner.exe
) else (
    echo ❌ 打包失败，请检查错误信息
    exit /b 1
)
