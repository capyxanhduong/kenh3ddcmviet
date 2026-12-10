#!/usr/bin/env python3
"""Tạo tập mới từ episodes/ep00_template.

Ví dụ:
    python pipeline/new_episode.py ep01
    python pipeline/new_episode.py ep02_ten_tap

Sao chép toàn bộ template thành episodes/<tên>/, rồi thay "ep00_template" bằng tên tập
và "ep00" bằng số tập (ep01) trong các file .json và .md. Không bao giờ ghi đè tập đã có.
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EPISODES = ROOT / "episodes"
TEMPLATE_NAME = "ep00_template"
NAME_PATTERN = re.compile(r"^(ep\d{2,3})(_[a-z0-9_]+)?$")


def fail(message):
    sys.exit(f"LỖI: {message}")


def create(name, episodes_dir):
    match = NAME_PATTERN.match(name)
    if not match:
        fail(f"tên {name!r} không hợp lệ. Dùng dạng ep01 hoặc ep01_ten_tap (chữ thường, không dấu).")
    number = match.group(1)
    if number == "ep00":
        fail("ep00 dành cho template")

    template = episodes_dir / TEMPLATE_NAME
    target = episodes_dir / name
    if not template.is_dir():
        fail(f"không thấy template {template}")
    if target.exists():
        fail(f"{target} đã tồn tại, không ghi đè")
    same_number = [p.name for p in episodes_dir.iterdir()
                   if p.is_dir() and (p.name == number or p.name.startswith(number + "_"))]
    if same_number:
        fail(f"số {number} đã dùng bởi {', '.join(same_number)}")

    shutil.copytree(template, target)
    changed = []
    for path in sorted(target.rglob("*")):
        if path.suffix.lower() not in (".json", ".md"):
            continue
        text = path.read_text(encoding="utf-8")
        updated = text.replace(TEMPLATE_NAME, name).replace("ep00", number)
        if updated != text:
            path.write_text(updated, encoding="utf-8")
            changed.append(path.relative_to(target).as_posix())
        if path.suffix.lower() == ".json":
            try:
                json.loads(updated)
            except json.JSONDecodeError as error:
                fail(f"{path} không còn là JSON hợp lệ sau khi thay: {error}")
    return target, changed


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("name", help="ví dụ ep01 hoặc ep01_ten_tap")
    parser.add_argument("--episodes-dir", type=Path, default=EPISODES, help=argparse.SUPPRESS)
    args = parser.parse_args()

    target, changed = create(args.name, args.episodes_dir)
    print(f"Đã tạo {target}")
    for item in changed:
        print(f"  cập nhật {item}")
    print("Bước tiếp theo: dùng skill topic-researcher để lập research_dossier.md. "
          "Nội dung mẫu trong 01_script/ và 00_packaging/ phải được thay toàn bộ.")


if __name__ == "__main__":
    main()
