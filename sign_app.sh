#!/bin/bash

# macOS 应用签名脚本（可选，用于加速启动）
# 需要 Apple Developer 账号

APP_PATH="dist/CodexSessionCleaner.app"

if [ ! -d "$APP_PATH" ]; then
    echo "❌ 错误: 找不到应用程序 $APP_PATH"
    echo "请先运行 ./build.sh 构建应用"
    exit 1
fi

echo "🔍 查找可用的签名身份..."
IDENTITIES=$(security find-identity -v -p codesigning | grep "Developer ID Application" | head -1)

if [ -z "$IDENTITIES" ]; then
    echo "⚠️  未找到 Developer ID Application 证书"
    echo ""
    echo "你可以使用 ad-hoc 签名（本地使用）："
    echo "  codesign --force --deep --sign - \"$APP_PATH\""
    echo ""
    echo "或者跳过签名，首次运行时右键点击应用选择「打开」"
    exit 0
fi

echo "✅ 找到签名身份"
echo "$IDENTITIES"
echo ""

# 提取身份 ID
IDENTITY=$(echo "$IDENTITIES" | sed -n 's/.*"\(.*\)".*/\1/p')

echo "🔐 开始签名应用..."
codesign --force --deep --sign "$IDENTITY" "$APP_PATH"

if [ $? -eq 0 ]; then
    echo "✅ 签名成功！"
    echo ""
    echo "验证签名："
    codesign --verify --verbose "$APP_PATH"
else
    echo "❌ 签名失败"
    echo ""
    echo "你可以使用 ad-hoc 签名："
    echo "  codesign --force --deep --sign - \"$APP_PATH\""
fi
