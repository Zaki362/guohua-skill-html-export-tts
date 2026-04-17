#!/usr/bin/env python3
"""
从飞书多维表格中按 batch_id 分页获取全部记录。
依赖 lark-base-skill CLI。

用法:
  python3 fetch_records.py \
    --app-token SVS7bLVX4axwiysf1eRliFuXgFd \
    --table-id tbl6xU6GP6P2MKnh \
    --batch-id "260414-盲盒new" \
    --output records.json
"""
import argparse
import json
import subprocess
import sys
import os

# lark-base-skill 的固定路径
LARK_BASE_DIR = "/opt/tiger/mira_nas/plugins/prod/builtin/skills/lark-base-skill"

def fetch_page(app_token, table_id, batch_id, page_size=10, page_token=None):
    """调用 lark-base CLI 获取一页记录"""
    cmd = [
        sys.executable, "-m", "lark_base", "list-records",
        app_token, table_id,
        "--filter", f'CurrentValue.[batch_id]="{batch_id}"',
        "--page-size", str(page_size),
    ]
    if page_token:
        cmd.extend(["--page-token", page_token])

    result = subprocess.run(
        cmd, capture_output=True, text=True, cwd=LARK_BASE_DIR
    )
    output = result.stdout
    if not output:
        raise RuntimeError(f"lark-base CLI returned no output. stderr: {result.stderr}")

    # 解析：输出以 "📋 列出记录: ..." 开头，后面跟 JSON
    json_start = output.index('{')
    data = json.loads(output[json_start:])

    if data.get("is_error"):
        raise RuntimeError(f"API error: {data.get('error', 'unknown')}")

    return data["data"]


def fetch_all(app_token, table_id, batch_id, page_size=10):
    """分页获取全部记录"""
    all_items = []
    page_token = None
    page_num = 0

    while True:
        page_num += 1
        print(f"  Fetching page {page_num}...", end="", flush=True)
        data = fetch_page(app_token, table_id, batch_id, page_size, page_token)
        items = data.get("items", [])
        all_items.extend(items)
        print(f" got {len(items)} records (total: {len(all_items)})")

        if data.get("has_more"):
            page_token = data.get("page_token")
        else:
            break

    return all_items


def main():
    parser = argparse.ArgumentParser(description="Fetch records from Lark Base by batch_id")
    parser.add_argument("--app-token", required=True, help="Lark Base app_token")
    parser.add_argument("--table-id", required=True, help="Table ID")
    parser.add_argument("--batch-id", required=True, help="batch_id to filter")
    parser.add_argument("--output", required=True, help="Output JSON file path")
    parser.add_argument("--page-size", type=int, default=10, help="Records per page (default: 10)")
    args = parser.parse_args()

    print(f"Fetching records for batch_id=\"{args.batch_id}\"...")
    items = fetch_all(args.app_token, args.table_id, args.batch_id, args.page_size)

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)

    print(f"\nDone! {len(items)} records saved to {args.output}")


if __name__ == "__main__":
    main()
