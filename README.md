# Codex Session Cleaner

用于移除 Codex 会话记录中的加密内容的 GUI 工具。

## 功能

- 通过 Session ID 查找并处理 `~/.codex/sessions/` 目录下的会话记录
- 自动移除 JSONL 文件中的 `encrypted_content` 字段
- 友好的图形界面，实时显示处理日志
- 支持处理多个匹配的会话文件
- **跨平台支持：macOS、Windows、Linux**

## 安装依赖

本项目使用 `uv` 管理依赖：

```bash
uv sync
```

## 运行方式

### 1. 直接运行 Python 脚本

```bash
uv run python remove_encrypted_content_gui.py
```

### 2. 打包成应用程序

#### macOS / Linux

使用提供的构建脚本：

```bash
./build.sh
```

打包完成后：
- **macOS**: 应用程序位于 `dist/CodexSessionCleaner.app`，可以拖到应用程序文件夹使用
- **Linux**: 可执行文件位于 `dist/CodexSessionCleaner`

#### Windows

使用 Windows 构建脚本：

```cmd
build.bat
```

打包完成后，可执行文件位于 `dist\CodexSessionCleaner.exe`

## 使用说明

1. 启动应用程序
2. 在输入框中输入 Session ID（例如：`019dffdb-110e-7671-a321-16490e44b34b`）
3. 点击「处理」按钮
4. 查看日志输出，确认处理结果

## 文件说明

- `remove_encrypted_content.py` - 命令行版本（交互式输入）
- `remove_encrypted_content_gui.py` - GUI 版本（PySide6）
- `CodexSessionCleaner.spec` - PyInstaller 配置文件（跨平台）
- `build.sh` - macOS/Linux 自动化打包脚本
- `build.bat` - Windows 自动化打包脚本
- `pyproject.toml` - 项目配置和依赖管理

## 技术栈

- Python 3.12+
- PySide6 (Qt for Python)
- PyInstaller
- uv (依赖管理)

## 平台支持

| 平台 | 构建脚本 | 输出文件 | 启动速度优化 |
|------|---------|---------|-------------|
| macOS | `./build.sh` | `dist/CodexSessionCleaner.app` | onedir 模式 + 可选签名 |
| Windows | `build.bat` | `dist\CodexSessionCleaner.exe` | onefile 模式 |
| Linux | `./build.sh` | `dist/CodexSessionCleaner` | onedir 模式 |

### macOS 启动速度优化

macOS 版本使用 **onedir** 模式打包，相比 onefile 模式启动速度提升 **3-5 倍**。

#### 进一步优化（可选）：

1. **Ad-hoc 签名**（推荐，无需开发者账号）：
   ```bash
   codesign --force --deep --sign - "dist/CodexSessionCleaner.app"
   ```

2. **开发者签名**（需要 Apple Developer 账号）：
   ```bash
   ./sign_app.sh
   ```

3. **首次运行**：如果遇到"无法打开"提示，右键点击应用选择「打开」，之后就能正常双击启动。

#### 性能对比：

- **onefile 模式**：首次启动 8-15 秒（需要解压）
- **onedir 模式**：首次启动 2-4 秒
- **onedir + 签名**：首次启动 1-2 秒

## 注意事项

- 处理前会自动创建临时文件，处理成功后替换原文件
- 支持处理多个匹配的会话文件
- 自动过滤 `.backup` 文件
- Windows 用户需要确保已安装 `uv` 并添加到 PATH
- macOS 用户建议使用 ad-hoc 签名以获得最佳启动速度
