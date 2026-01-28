#!/usr/bin/env python3
import argparse
import re
from pathlib import Path

LOG_DIR = Path("logs")
OUTPUT_FILE = "out.info"


def extract_log_number(log_file):
    """从日志文件名中提取数字，用于排序
    例如: ai_server.2.log -> 2, ai_server.1.log -> 1, ai_server.log -> 0
    """
    match = re.search(r"\.(\d+)\.log$", log_file.name)
    if match:
        return int(match.group(1))
    return 0  # 没有数字的文件返回 0，会排在最后


def grep_logs(include_keywords, exclude_keywords, output=OUTPUT_FILE, files=None):
    # 统一转小写，避免重复转换
    include_keywords = [k.lower() for k in include_keywords]
    exclude_keywords = [k.lower() for k in exclude_keywords]

    # 如果指定了文件，使用指定的文件；否则使用默认的日志目录
    if files:
        log_files = [Path(f) for f in files]
    else:
        # 按文件名中的数字降序排序（数字大的在前，没有数字的排在最后）
        log_files = sorted(LOG_DIR.glob("*.log"), key=extract_log_number, reverse=True)

    with open(output, "w", encoding="utf-8") as out:
        for log_file in log_files:
            with open(log_file, encoding="utf-8", errors="ignore") as f:
                for line in f:
                    line_lower = line.lower()

                    # ❌ 命中任意排除关键字，直接跳过
                    if any(k in line_lower for k in exclude_keywords):
                        continue

                    # ✅ 必须命中所有包含关键字
                    if all(k in line_lower for k in include_keywords):
                        out.write(line)


def main():
    parser = argparse.ArgumentParser(
        description="从日志文件中筛选包含/排除指定关键字的行",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 只包含关键字（AND 关系，必须同时包含所有关键字）
  python logtool.py -i "[json]" -i 'actorid":130' -i 'ROUND__":1'

  # 包含和排除关键字组合
  python logtool.py -i "error" -e "debug" -e "trace"

  # 指定输出文件
  python logtool.py -i "error" -o "errors.log"

  # 指定要搜索的文件
  python logtool.py -i "error" -f logs/ai_server.log -f logs/ai_server.1.log
        """,
    )
    parser.add_argument(
        "-i",
        "--include",
        action="append",
        default=[],
        help="必须包含的关键字（可多次使用，AND 关系）",
    )
    parser.add_argument(
        "-e",
        "--exclude",
        action="append",
        default=[],
        help="不能包含的关键字（可多次使用，OR 关系）",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=OUTPUT_FILE,
        help=f"输出文件名（默认: {OUTPUT_FILE}）",
    )
    parser.add_argument(
        "-f",
        "--file",
        action="append",
        default=[],
        help="指定要搜索的日志文件（可多次使用，不指定则搜索 logs/ 目录）",
    )

    args = parser.parse_args()

    if not args.include:
        parser.error("至少需要指定一个 -i/--include 关键字")

    grep_logs(args.include, args.exclude, args.output, args.file)


if __name__ == "__main__":
    main()
