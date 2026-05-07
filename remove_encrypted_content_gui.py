#!/usr/bin/env python3
import json
import sys
from pathlib import Path
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                               QHBoxLayout, QLabel, QLineEdit, QPushButton,
                               QTextEdit, QGroupBox, QMessageBox)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont

def find_session_file(session_id):
    """
    在 ~/.codex/sessions/ 目录中查找包含指定 session_id 的文件

    Args:
        session_id: 会话ID

    Returns:
        Path对象列表
    """
    sessions_dir = Path.home() / ".codex" / "sessions"

    # 搜索所有匹配的 jsonl 文件
    pattern = f"**/*{session_id}*.jsonl"
    matches = list(sessions_dir.glob(pattern))

    # 过滤掉 .backup 文件
    matches = [f for f in matches if not f.name.endswith('.backup')]

    return matches


class ProcessThread(QThread):
    """处理线程"""
    log_signal = Signal(str)
    finished_signal = Signal(bool)

    def __init__(self, session_id):
        super().__init__()
        self.session_id = session_id

    def run(self):
        """执行处理"""
        try:
            success = self.remove_encrypted_content(self.session_id)
            self.finished_signal.emit(success)
        except Exception as e:
            self.log_signal.emit(f"\n❌ 发生异常: {e}\n")
            self.finished_signal.emit(False)

    def remove_encrypted_content(self, session_id):
        """
        移除指定 session 对话记录中的 encrypted_content 字段

        Args:
            session_id: 会话ID
        """
        # 查找文件
        matches = find_session_file(session_id)

        if not matches:
            self.log_signal.emit(f"❌ 错误: 找不到包含 session_id '{session_id}' 的会话文件\n")
            self.log_signal.emit(f"搜索路径: ~/.codex/sessions/\n")
            return False

        if len(matches) > 1:
            self.log_signal.emit(f"⚠️  警告: 找到 {len(matches)} 个匹配的文件:\n")
            for f in matches:
                self.log_signal.emit(f"  - {f.name}\n")
            self.log_signal.emit(f"将处理所有匹配的文件\n\n")

        success_count = 0
        for input_file in matches:
            self.log_signal.emit(f"\n📄 处理文件: {input_file.name}\n")

            # 创建临时输出文件
            output_file = input_file.with_suffix('.jsonl.tmp')

            try:
                # 处理文件
                processed_count = 0
                total_count = 0

                with open(input_file, 'r', encoding='utf-8') as f_in, \
                     open(output_file, 'w', encoding='utf-8') as f_out:
                    for line in f_in:
                        total_count += 1
                        try:
                            data = json.loads(line)
                            if 'payload' in data and 'encrypted_content' in data['payload']:
                                del data['payload']['encrypted_content']
                                processed_count += 1
                            f_out.write(json.dumps(data, ensure_ascii=False) + '\n')
                        except json.JSONDecodeError:
                            # 如果解析失败，保持原样
                            f_out.write(line)

                # 替换原文件
                output_file.replace(input_file)

                self.log_signal.emit(f"  ✓ 总行数: {total_count}\n")
                self.log_signal.emit(f"  ✓ 移除 encrypted_content: {processed_count} 条\n")
                success_count += 1

            except Exception as e:
                self.log_signal.emit(f"  ❌ 错误: {e}\n")
                # 清理临时文件
                if output_file.exists():
                    output_file.unlink()

        if success_count > 0:
            self.log_signal.emit(f"\n🎉 成功处理 {success_count}/{len(matches)} 个文件!\n")
            return True
        else:
            return False


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Codex Session Cleaner")
        self.setMinimumSize(700, 500)

        # 创建中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        # 标题
        title_label = QLabel("移除 Codex Session 加密内容")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # Session ID 输入组
        input_group = QGroupBox("Session ID")
        input_layout = QHBoxLayout()
        input_group.setLayout(input_layout)

        self.session_id_input = QLineEdit()
        self.session_id_input.setPlaceholderText("请输入 Session ID (例如: 019dffdb-110e-7671-a321-16490e44b34b)")
        self.session_id_input.setFont(QFont("Courier", 11))
        input_layout.addWidget(self.session_id_input)

        self.process_button = QPushButton("处理")
        self.process_button.setMinimumWidth(100)
        self.process_button.clicked.connect(self.process_session)
        input_layout.addWidget(self.process_button)

        main_layout.addWidget(input_group)

        # 日志输出组
        log_group = QGroupBox("处理日志")
        log_layout = QVBoxLayout()
        log_group.setLayout(log_layout)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Courier", 10))
        log_layout.addWidget(self.log_text)

        main_layout.addWidget(log_group)

        # 底部按钮
        button_layout = QHBoxLayout()

        clear_button = QPushButton("清空日志")
        clear_button.clicked.connect(self.clear_log)
        button_layout.addWidget(clear_button)

        button_layout.addStretch()

        about_button = QPushButton("关于")
        about_button.clicked.connect(self.show_about)
        button_layout.addWidget(about_button)

        main_layout.addLayout(button_layout)

        # 初始提示
        self.log("欢迎使用 Codex Session Cleaner!\n")
        self.log("请输入 Session ID 并点击「处理」按钮\n")
        self.log("=" * 60 + "\n\n")

        # 处理线程
        self.process_thread = None

    def log(self, message):
        """添加日志消息"""
        self.log_text.append(message.rstrip())
        self.log_text.ensureCursorVisible()

    def clear_log(self):
        """清空日志"""
        self.log_text.clear()

    def show_about(self):
        """显示关于对话框"""
        QMessageBox.information(
            self,
            "关于",
            "Codex Session Cleaner v1.0\n\n"
            "用于移除 Codex 会话记录中的加密内容\n\n"
            "文件路径: ~/.codex/sessions/"
        )

    def process_session(self):
        """处理 session"""
        session_id = self.session_id_input.text().strip()

        if not session_id:
            QMessageBox.warning(self, "警告", "请输入 Session ID")
            return

        # 禁用按钮
        self.process_button.setEnabled(False)

        # 清空之前的日志
        self.log("\n" + "=" * 60)
        self.log(f"开始处理 Session ID: {session_id}")
        self.log("=" * 60 + "\n")

        # 创建并启动处理线程
        self.process_thread = ProcessThread(session_id)
        self.process_thread.log_signal.connect(self.log)
        self.process_thread.finished_signal.connect(self.on_process_finished)
        self.process_thread.start()

    def on_process_finished(self, success):
        """处理完成回调"""
        self.process_button.setEnabled(True)

        if success:
            QMessageBox.information(self, "成功", "处理完成！")
        else:
            QMessageBox.critical(self, "失败", "处理失败，请查看日志")


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
