#!/usr/bin/env python3
"""
局域网一键导入小火箭辅助工具（免手动复制文件，iPhone 扫码即导！）
用法：
  python3 scripts/serve_import.py [端口，默认 8765]
原理：
  在局域网临时开启只读静态文件服务，输出可直接复制/打开的 Shadowrocket 配置与模块链接。
  注意：仅用于首次体验或内网快速导入；若需手机外网自动更新，建议推送至 GitHub 使用远程直链！
"""

import http.server
import socket
import socketserver
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def get_lan_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        # 强制 UTF-8 避免小火箭或浏览器预览中文乱码
        if self.path.endswith((".conf", ".sgmodule", ".module", ".list", ".txt")):
            self.send_header("Content-Type", "text/plain; charset=utf-8")
        super().end_headers()

def main() -> int:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    ip = get_lan_ip()
    base = f"http://{ip}:{port}"
    print("=" * 72)
    print(f"Shadowrocket 局域网快速导入服务已启动: {base}")
    print("请确保 iPhone 与本机处于同一 Wi-Fi 下，然后复制下方链接到小火箭：")
    print("-" * 72)
    print("[配置 -> 右上角 + 号导入远程文件]")
    print(f"  1) 旗舰超精细分流（零部署，内置全部上游自动更新）:")
    print(f"     {base}/config/sr_pro_split.conf")
    print(f"  2) 旗舰超精细极速版（需搭配下方两个 ultra_ 模块）:")
    print(f"     {base}/config/sr_pro_split_hub.conf")
    print(f"  3) 极简白名单（仿 GMOogway，搭配 sr_ 模块）:")
    print(f"     {base}/config/sr_whitelist_tiny.conf")
    print("-" * 72)
    print("[配置 -> 模块 -> 右上角 + 号导入]")
    for mod in [
        "ultra_reject_lite.sgmodule",
        "ultra_pro_split.sgmodule",
        "sr_custom_override.sgmodule",
        "sr_quic_block.sgmodule",
        "sr_reject_lite.sgmodule",
        "sr_proxy_list.sgmodule",
        "sr_direct_list.sgmodule",
    ]:
        print(f"  - {base}/modules/{mod}")
    print("-" * 72)
    sr_scheme = "shadowrocket://config/add/" + urllib.parse.quote(f"{base}/config/sr_pro_split.conf", safe="")
    print("Safari 一键唤起小火箭导入旗舰配置链接：")
    print(f"  {sr_scheme}")
    print("=" * 72)
    print("按 Ctrl+C 停止服务。\n")

    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("0.0.0.0", port), QuietHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n已停止局域网导入服务。")
    return 0

if __name__ == "__main__":
    sys.exit(main())
