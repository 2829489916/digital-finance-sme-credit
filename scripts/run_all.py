# -*- coding: utf-8 -*-
"""一键运行入口：fetch -> prepare -> analyze -> visualize。"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import analyze, config, fetch, prepare, visualize  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description="数字普惠金融与专精特新企业融资约束")
    parser.add_argument("--demo", action="store_true", help="使用内置示例数据（无需联网）")
    parser.add_argument("--full", action="store_true", help="联网抓取真实数据")
    parser.add_argument("--start", type=int, default=config.START_YEAR)
    parser.add_argument("--end", type=int, default=config.END_YEAR)
    args = parser.parse_args()

    if not args.demo and not args.full:
        parser.error("请指定 --demo 或 --full")

    config.START_YEAR = args.start
    config.END_YEAR = args.end

    if args.full:
        fetch.fetch_all(start=args.start, end=args.end)

    panel = prepare.build_panel(full=args.full)
    prepare.save_panel(panel)
    analyze.run()
    visualize.run()
    print("[run_all] 全部完成。")


if __name__ == "__main__":
    main()
