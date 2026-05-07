#!/bin/bash

# Codex Session Cleaner 打包脚本 (macOS/Linux)

echo "🚀 开始打包 Codex Session Cleaner..."

# 使用 uv 同步依赖
echo "📥 同步依赖..."
uv sync

# 清理旧的构建文件
echo "🧹 清理旧的构建文件..."
rm -rf build dist

# 使用 PyInstaller 打包
echo "📦 使用 PyInstaller 打包..."
uv run python -m PyInstaller CodexSessionCleaner.spec

# 检查打包结果
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    if [ -d "dist/CodexSessionCleaner.app" ]; then
        echo "✅ 打包成功！"
        echo "📍 应用位置: dist/CodexSessionCleaner.app"
        echo ""
        echo "🚀 启动速度优化建议："
        echo "   codesign --force --deep --sign - \"dist/CodexSessionCleaner.app\""
        echo ""
        echo "🎉 你可以将 dist/CodexSessionCleaner.app 拖到应用程序文件夹使用"
    else
        echo "❌ 打包失败，请检查错误信息"
        exit 1
    fi
else
    # Linux
    if [ -f "dist/CodexSessionCleaner" ]; then
        echo "✅ 打包成功！"
        echo "📍 应用位置: dist/CodexSessionCleaner"
        echo ""
        echo "🎉 你可以直接运行 dist/CodexSessionCleaner"
        chmod +x dist/CodexSessionCleaner
    else
        echo "❌ 打包失败，请检查错误信息"
        exit 1
    fi
fi
