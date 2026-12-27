#!/usr/bin/env python3
"""
一键将项目内所有配置、模块、README 与文档中的占位符仓库地址替换为你自己的 GitHub 仓库。
用法：
  python3 scripts/sync_repo_url.py <你的GitHub用户名> [仓库名，默认 shadowrocket-rules]
示例：
  python3 scripts/sync_repo_url.py alice shadowrocket-rules
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGETS = [
    ROOT / "README.md",
    *sorted((ROOT / "config").glob("*.conf")),
    *sorted((ROOT / "modules").glob("*.sgmodule")),
    *sorted((ROOT / "docs").glob("*.md")),
]

def main() -> int:
    if len(sys.argv) < 2:
        print("用法: python3 scripts/sync_repo_url.py <GitHub用户名> [仓库名]")
        return 1
    user = sys.argv[1].strip()
    repo = sys.argv[2].strip() if len(sys.argv) >= 3 else "shadowrocket-rules"
    old_slug = "YOUR_GITHUB_USER/shadowrocket-rules"
    new_slug = f"{user}/{repo}"
    changed = 0
    for p in TARGETS:
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8")
        if old_slug in text or "YOUR_GITHUB_USER" in text:
            updated = text.replace(old_slug, new_slug).replace("YOUR_GITHUB_USER", user)
            p.write_text(updated, encoding="utf-8")
            changed += 1
            print(f"  ✓ 已更新 {p.relative_to(ROOT)}")
    print(f"\n完成！共更新 {changed} 个文件，你的仓库已绑定为: https://github.com/{new_slug}")
    print(f"你的旗舰极速配置直链: https://cdn.jsdelivr.net/gh/{new_slug}@main/config/sr_pro_split.conf")
    return 0

if __name__ == "__main__":
    sys.exit(main())
