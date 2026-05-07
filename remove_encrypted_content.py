#!/usr/bin/env python3
import json
import sys
from pathlib import Path

def find_session_file(session_id):
    """
    在 ~/.codex/sessions/ 目录中查找包含指定 session_id 的文件

    Args:
        session_id: 会话ID (例如: 019dffdb-110e-7671-a321-16490e44b34b)

    Returns:
        Path对象或None
    """
    sessions_dir = Path.home() / ".codex" / "sessions"

    # 搜索所有匹配的 jsonl 文件
    pattern = f"**/*{session_id}*.jsonl"
    matches = list(sessions_dir.glob(pattern))

    # 过滤掉 .backup 文件
    matches = [f for f in matches if not f.name.endswith('.backup')]

    if not matches:
        return None

    if len(matches) > 1:
        print(f"警告: 找到多个匹配的文件:", file=sys.stderr)
        for f in matches:
            print(f"  - {f}", file=sys.stderr)
        print(f"将使用第一个文件", file=sys.stderr)

    return matches[0]

def remove_encrypted_content(session_id):
    """
    移除指定 session 对话记录中的 encrypted_content 字段

    Args:
        session_id: 会话ID (例如: 019dffdb-110e-7671-a321-16490e44b34b)
    """
    # 查找文件
    input_file = find_session_file(session_id)

    if not input_file:
        print(f"错误: 找不到包含 session_id '{session_id}' 的会话文件", file=sys.stderr)
        print(f"搜索路径: ~/.codex/sessions/", file=sys.stderr)
        return False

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

        print(f"✓ 处理完成!")
        print(f"  会话ID: {session_id}")
        print(f"  文件路径: {input_file}")
        print(f"  总行数: {total_count}")
        print(f"  移除 encrypted_content 字段: {processed_count} 条")
        return True

    except Exception as e:
        print(f"错误: 处理文件时出错: {e}", file=sys.stderr)
        # 清理临时文件
        if output_file.exists():
            output_file.unlink()
        return False

def main():
    # 如果没有提供命令行参数，则交互式输入
    if len(sys.argv) == 1:
        print("请输入 session_id:")
        session_id = input().strip()
        if not session_id:
            print("错误: session_id 不能为空", file=sys.stderr)
            sys.exit(1)
    elif len(sys.argv) == 2:
        session_id = sys.argv[1]
    else:
        print("用法: python remove_encrypted_content.py [session_id]", file=sys.stderr)
        print("", file=sys.stderr)
        print("示例:", file=sys.stderr)
        print("  python remove_encrypted_content.py 01JGVHXQVVVVVVVVVVVVVV", file=sys.stderr)
        print("  python remove_encrypted_content.py  # 交互式输入", file=sys.stderr)
        print("", file=sys.stderr)
        print("说明:", file=sys.stderr)
        print("  自动处理 ~/.codex/sessions/<session_id>/transcript.jsonl", file=sys.stderr)
        print("  移除其中的 encrypted_content 字段", file=sys.stderr)
        sys.exit(1)

    success = remove_encrypted_content(session_id)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
