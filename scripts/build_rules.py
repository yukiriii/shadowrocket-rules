#!/usr/bin/env python3
"""
Shadowrocket 规则与模块全自动构建引擎（零第三方依赖 · Python 3 标准库）

设计亮点：
1. 学习并全面升级自 GMOogway/shadowrocket-rules：开源自动构建 + GitHub Actions 每日定时更新
2. 后缀树剪枝（Domain Suffix Pruning）：自动剔除已被父域名覆盖的冗余子域名，显著降低小火箭内存占用
3. 严格防误杀冲突消解：自动排除 AI / Apple Intelligence / Cloudflare / 认证 / 支付等关键域名
4. 双模式全覆盖产出：
   - 通用极简模式模块（DIRECT / PROXY / REJECT）：sr_direct_list / sr_proxy_list / sr_reject_lite / sr_reject_full
   - 超精细分流聚合模块（绑定 36 个细分策略组，1 次 HTTP 请求秒级更新）：ultra_pro_split / ultra_reject_lite
   - 实用增强小模块：sr_custom_override / sr_quic_block
5. 内置严格语法与策略组引用一致性校验器，杜绝坏规则发布
"""

from __future__ import annotations

import base64
import concurrent.futures
import datetime as dt
import ipaddress
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

ROOT = Path(__file__).resolve().parent.parent
FACTORY_DIR = ROOT / "factory"
MODULES_DIR = ROOT / "modules"
CONFIG_DIR = ROOT / "config"
STATS_PATH = ROOT / "build_stats.json"

# 可通过环境变量自定义主页地址（GitHub Actions 会自动注入 GITHUB_REPOSITORY）
GITHUB_REPO = os.environ.get("GITHUB_REPOSITORY", "YOUR_GITHUB_USER/shadowrocket-rules")
HOMEPAGE = f"https://github.com/{GITHUB_REPO}"
PUBLISHER = GITHUB_REPO.split("/")[0]

# 上游源定义（每个源均配备主 URL 与镜像回退 URL，高可用防限流）
BM7_CDN = "https://cdn.jsdelivr.net/gh/blackmatrix7/ios_rule_script@master/rule/Shadowrocket"
BM7_RAW = "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Shadowrocket"

def bm7_urls(rel: str) -> List[str]:
    return [f"{BM7_CDN}/{rel}", f"{BM7_RAW}/{rel}"]

CORE_SOURCES: Dict[str, List[str]] = {
    "dnsmasq_china": [
        "https://cdn.jsdelivr.net/gh/felixonmars/dnsmasq-china-list@master/accelerated-domains.china.conf",
        "https://raw.githubusercontent.com/felixonmars/dnsmasq-china-list/master/accelerated-domains.china.conf",
    ],
    "dnsmasq_apple": [
        "https://cdn.jsdelivr.net/gh/felixonmars/dnsmasq-china-list@master/apple.china.conf",
        "https://raw.githubusercontent.com/felixonmars/dnsmasq-china-list/master/apple.china.conf",
    ],
    "loyal_direct": [
        "https://cdn.jsdelivr.net/gh/Loyalsoldier/v2ray-rules-dat@release/direct-list.txt",
        "https://raw.githubusercontent.com/Loyalsoldier/v2ray-rules-dat/release/direct-list.txt",
    ],
    "loyal_proxy": [
        "https://cdn.jsdelivr.net/gh/Loyalsoldier/v2ray-rules-dat@release/proxy-list.txt",
        "https://raw.githubusercontent.com/Loyalsoldier/v2ray-rules-dat/release/proxy-list.txt",
    ],
    "loyal_gfw": [
        "https://cdn.jsdelivr.net/gh/Loyalsoldier/v2ray-rules-dat@release/gfw.txt",
        "https://raw.githubusercontent.com/Loyalsoldier/v2ray-rules-dat/release/gfw.txt",
    ],
    "gfwlist": [
        "https://cdn.jsdelivr.net/gh/gfwlist/gfwlist@master/gfwlist.txt",
        "https://raw.githubusercontent.com/gfwlist/gfwlist/master/gfwlist.txt",
    ],
    "awavenue": [
        "https://cdn.jsdelivr.net/gh/TG-Twilight/AWAvenue-Ads-Rule@main/AWAvenue-Ads-Rule.txt",
        "https://raw.githubusercontent.com/TG-Twilight/AWAvenue-Ads-Rule/main/AWAvenue-Ads-Rule.txt",
    ],
    "sukka_reject_drop": [
        "https://ruleset.skk.moe/List/non_ip/reject-drop.conf",
    ],
    "sukka_reject": [
        "https://ruleset.skk.moe/List/non_ip/reject.conf",
    ],
    "anti_ad": [
        "https://anti-ad.net/surge2.txt",
        "https://cdn.jsdelivr.net/gh/privacy-protection-tools/anti-AD@master/anti-ad-surge2.txt",
    ],
    "loyal_reject": [
        "https://cdn.jsdelivr.net/gh/Loyalsoldier/v2ray-rules-dat@release/reject-list.txt",
        "https://raw.githubusercontent.com/Loyalsoldier/v2ray-rules-dat/release/reject-list.txt",
    ],
}

# 超精细分流映射表（严格按匹配优先级从高到低排列！）
# 每项：(策略组名称, [(上游名称, bm7相对路径), ...], [custom_platforms 区块名, ...])
ULTRA_SPLIT_SPEC: List[Tuple[str, List[Tuple[str, str]], List[str]]] = [
    ("🎯 全球直连", [("Lan", "Lan/Lan.list")], []),
    # AI 平台（必须高于 Google / Apple / Microsoft / GitHub）
    ("💬 OpenAI", [("OpenAI", "OpenAI/OpenAI.list")], ["OpenAI"]),
    ("🧠 Claude", [("Claude", "Claude/Claude.list")], ["Claude"]),
    ("✨ Gemini", [("Gemini", "Gemini/Gemini.list")], ["Gemini"]),
    ("💻 其他 AI & Apple AI", [("Copilot", "Copilot/Copilot.list")], ["OtherAI", "AppleAI"]),
    # 流媒体平台（必须高于 Google / Amazon / Apple / BiliBili）
    ("📹 YouTube", [("YouTube", "YouTube/YouTube.list"), ("YouTubeMusic", "YouTubeMusic/YouTubeMusic.list")], []),
    ("🎥 Netflix", [("Netflix", "Netflix/Netflix.list")], []),
    ("🏰 Disney+", [("Disney", "Disney/Disney.list")], []),
    ("🎵 TikTok", [("TikTok", "TikTok/TikTok.list")], []),
    ("🎧 Spotify", [("Spotify", "Spotify/Spotify.list")], []),
    ("🟣 HBO & Prime", [
        ("HBO", "HBO/HBO.list"),
        ("HBOAsia", "HBOAsia/HBOAsia.list"),
        ("AmazonPrimeVideo", "AmazonPrimeVideo/AmazonPrimeVideo.list"),
        ("Hulu", "Hulu/Hulu.list"),
        ("ParamountPlus", "ParamountPlus/ParamountPlus.list"),
        ("Peacock", "Peacock/Peacock.list"),
        ("DiscoveryPlus", "DiscoveryPlus/DiscoveryPlus.list"),
        ("AppleTV", "AppleTV/AppleTV.list"),
    ], ["HBOPrime"]),
    ("📺 巴哈姆特 & 港澳台", [
        ("Bahamut", "Bahamut/Bahamut.list"),
        ("ViuTV", "ViuTV/ViuTV.list"),
        ("TVB", "TVB/TVB.list"),
        ("BiliBiliIntl", "BiliBiliIntl/BiliBiliIntl.list"),
        ("KKTV", "KKTV/KKTV.list"),
        ("LineTV", "LineTV/LineTV.list"),
        ("LiTV", "LiTV/LiTV.list"),
        ("iQIYIIntl", "iQIYIIntl/iQIYIIntl.list"),
        ("WeTV", "WeTV/WeTV.list"),
    ], ["HKTWMedia"]),
    ("🇯🇵 日韩流媒体 & ACG", [
        ("Niconico", "Niconico/Niconico.list"),
        ("AbemaTV", "AbemaTV/AbemaTV.list"),
        ("DMM", "DMM/DMM.list"),
        ("Pixiv", "Pixiv/Pixiv.list"),
        ("Twitch", "Twitch/Twitch.list"),
    ], ["JPACGMedia"]),
    ("🌏 其他海外影音", [
        ("BBC", "BBC/BBC.list"),
        ("DAZN", "DAZN/DAZN.list"),
        ("Vimeo", "Vimeo/Vimeo.list"),
        ("SoundCloud", "SoundCloud/SoundCloud.list"),
        ("Deezer", "Deezer/Deezer.list"),
        ("GlobalMedia", "GlobalMedia/GlobalMedia.list"),
    ], ["OtherMedia"]),
    ("📺 哔哩哔哩", [("BiliBili", "BiliBili/BiliBili.list")], []),
    # 社交、开发、电商、支付加密、游戏、微软与苹果
    ("✈️ Telegram", [("Telegram", "Telegram/Telegram.list")], []),
    ("🐦 社交平台", [
        ("Twitter", "Twitter/Twitter.list"),
        ("Instagram", "Instagram/Instagram.list"),
        ("Threads", "Threads/Threads.list"),
        ("Facebook", "Facebook/Facebook.list"),
        ("Whatsapp", "Whatsapp/Whatsapp.list"),
        ("Discord", "Discord/Discord.list"),
        ("Reddit", "Reddit/Reddit.list"),
        ("Line", "Line/Line.list"),
        ("LinkedIn", "LinkedIn/LinkedIn.list"),
        ("Pinterest", "Pinterest/Pinterest.list"),
    ], []),
    ("🔍 Google 服务", [("Google", "Google/Google.list")], []),
    ("🐙 GitHub & 开发者", [
        ("GitHub", "GitHub/GitHub.list"),
        ("GitLab", "GitLab/GitLab.list"),
        ("Cloudflare", "Cloudflare/Cloudflare.list"),
        ("Docker", "Docker/Docker.list"),
        ("Oracle", "Oracle/Oracle.list"),
        ("DigitalOcean", "DigitalOcean/DigitalOcean.list"),
        ("Notion", "Notion/Notion.list"),
        ("Figma", "Figma/Figma.list"),
        ("Dropbox", "Dropbox/Dropbox.list"),
        ("Speedtest", "Speedtest/Speedtest.list"),
    ], ["DevCloud"]),
    ("🛒 跨境电商", [
        ("Amazon", "Amazon/Amazon.list"),
        ("eBay", "eBay/eBay.list"),
        ("Shopify", "Shopify/Shopify.list"),
    ], ["Ecommerce"]),
    ("💳 支付与加密", [
        ("PayPal", "PayPal/PayPal.list"),
        ("Binance", "Binance/Binance.list"),
        ("OKX", "OKX/OKX.list"),
        ("Crypto", "Crypto/Crypto.list"),
    ], ["FinanceCrypto"]),
    ("🎯 全球直连", [("SteamCN", "SteamCN/SteamCN.list")], []),
    ("🎮 游戏平台", [
        ("Steam", "Steam/Steam.list"),
        ("Sony", "Sony/Sony.list"),
        ("Nintendo", "Nintendo/Nintendo.list"),
        ("Epic", "Epic/Epic.list"),
        ("Xbox", "Xbox/Xbox.list"),
        ("Blizzard", "Blizzard/Blizzard.list"),
        ("EA", "EA/EA.list"),
        ("Ubisoft", "Ubisoft/Ubisoft.list"),
        ("Riot", "Riot/Riot.list"),
        ("HoYoverse", "HoYoverse/HoYoverse.list"),
        ("Game", "Game/Game.list"),
    ], []),
    ("🪟 Microsoft", [("Microsoft", "Microsoft/Microsoft.list"), ("OneDrive", "OneDrive/OneDrive.list")], []),
    ("🍎 Apple 服务", [
        ("Apple_Domain", "Apple/Apple_Domain.list"),
        ("Apple", "Apple/Apple.list"),
    ], []),
]

DOMAIN_RE = re.compile(
    r"^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z0-9][a-z0-9-]{0,61}[a-z0-9]$"
)
VALID_SR_RULE_TYPES = {
    "DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "USER-AGENT", "URL-REGEX",
    "IP-CIDR", "IP-CIDR6", "IP-ASN", "GEOIP", "RULE-SET", "DOMAIN-SET",
    "DST-PORT", "PROTOCOL", "AND", "OR", "NOT", "FINAL",
}
BUILTIN_POLICIES = {
    "DIRECT", "PROXY", "REJECT", "REJECT-DROP", "REJECT-NO-DROP",
    "REJECT-200", "REJECT-IMG", "REJECT-TINYGIF", "REJECT-DICT", "REJECT-ARRAY",
}

def is_valid_domain(domain: str) -> bool:
    d = domain.strip().lower().rstrip(".")
    if len(d) < 3 or len(d) > 253 or "." not in d:
        return False
    # 拒绝纯 IPv4 误当成域名
    if all(part.isdigit() for part in d.split(".")):
        return False
    return bool(DOMAIN_RE.match(d))

def fetch_url(urls: Sequence[str], name: str, timeout: int = 20) -> str:
    last_err: Optional[Exception] = None
    for url in urls:
        for attempt in range(3):
            try:
                req = urllib.request.Request(
                    url,
                    headers={"User-Agent": "Shadowrocket-Rules-Builder/2.0"},
                )
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    return resp.read().decode("utf-8", errors="replace")
            except Exception as e:
                last_err = e
                time.sleep(0.8 * (attempt + 1))
    raise RuntimeError(f"抓取上游 [{name}] 失败: {last_err}")

def parse_dnsmasq(text: str) -> Set[str]:
    out: Set[str] = set()
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("server=/"):
            parts = s.split("/")
            if len(parts) >= 3 and is_valid_domain(parts[1]):
                out.add(parts[1].lower())
    return out

def parse_domain_list(text: str) -> Tuple[Set[str], Set[str]]:
    """返回 (suffixes, full_domains)，兼容 Loyalsoldier / DOMAIN-SET / .domain 格式"""
    suffixes: Set[str] = set()
    fulls: Set[str] = set()
    for raw in text.splitlines():
        s = raw.strip()
        if not s or s.startswith("#") or s.startswith("!"):
            continue
        if s.startswith("regexp:"):
            continue
        if s.startswith("full:"):
            d = s[5:].strip().lower()
            if is_valid_domain(d):
                fulls.add(d)
        elif s.startswith("domain:"):
            d = s[7:].strip().lower()
            if is_valid_domain(d):
                suffixes.add(d)
        elif s.startswith("."):
            d = s[1:].strip().lower()
            if is_valid_domain(d):
                suffixes.add(d)
        else:
            d = s.lower()
            if is_valid_domain(d):
                suffixes.add(d)
    return suffixes, fulls

def parse_adblock(text: str) -> Tuple[Set[str], Set[str]]:
    """解析 AdBlock/AWAvenue 规则，返回 (blocked_suffixes, allow_exceptions)"""
    blocked: Set[str] = set()
    allowed: Set[str] = set()
    for raw in text.splitlines():
        s = raw.strip()
        if not s or s.startswith("!") or s.startswith("[") or s.startswith("#"):
            continue
        if s.startswith("@@||"):
            body = s[4:].split("^")[0].split("$")[0].split("/")[0].lower()
            if is_valid_domain(body):
                allowed.add(body)
        elif s.startswith("||"):
            # 忽略含路径或特殊修饰的复杂元素隐藏规则，只提取纯净域名级拦截
            rest = s[2:]
            if "/" in rest.split("^")[0]:
                continue
            body = rest.split("^")[0].split("$")[0].lower()
            if is_valid_domain(body):
                blocked.add(body)
    return blocked, allowed

def parse_gfwlist(b64_text: str) -> Set[str]:
    try:
        decoded = base64.b64decode(b64_text).decode("utf-8", errors="replace")
    except Exception:
        decoded = b64_text
    out: Set[str] = set()
    for raw in decoded.splitlines():
        s = raw.strip()
        if not s or s.startswith("!") or s.startswith("[") or s.startswith("@@") or s.startswith("/"):
            continue
        s = re.sub(r"^\|\|?", "", s)
        s = re.sub(r"^https?://", "", s)
        s = s.lstrip(".")
        host = s.split("/")[0].split("^")[0].split("*")[0].split(":")[0].lower()
        if is_valid_domain(host):
            out.add(host)
    return out

def normalize_rule_line(raw: str) -> Optional[Tuple[str, str]]:
    """
    解析标准 Shadowrocket/Surge/DOMAIN-SET 单行规则，返回 (rule_type, rule_value)（不含策略名）。
    自动清理 Surge 专属参数，校验 IP-CIDR 格式。
    """
    s = raw.strip()
    if not s or s.startswith("#") or s.startswith("!") or s.startswith("["):
        return None
    # 兼容 DOMAIN-SET 写法（如 .apple.com）
    if "," not in s:
        if s.startswith("."):
            d = s[1:].strip().lower()
            if is_valid_domain(d):
                return ("DOMAIN-SUFFIX", d)
        elif s.startswith("full:"):
            d = s[5:].strip().lower()
            if is_valid_domain(d):
                return ("DOMAIN", d)
        elif s.startswith("keyword:"):
            kw = s[8:].strip()
            if kw:
                return ("DOMAIN-KEYWORD", kw)
        elif s.startswith("ip-cidr:"):
            cidr = s[8:].strip()
            try:
                net = ipaddress.ip_network(cidr, strict=False)
                rtype = "IP-CIDR6" if net.version == 6 else "IP-CIDR"
                return (rtype, str(net))
            except ValueError:
                return None
        elif is_valid_domain(s):
            return ("DOMAIN-SUFFIX", s.lower())
        return None

    parts = [p.strip() for p in s.split(",")]
    rtype = parts[0].upper()
    if len(parts) < 2:
        return None
    val = parts[1]

    if rtype == "DOMAIN-SUFFIX":
        v = val.lower().lstrip(".")
        return (rtype, v) if is_valid_domain(v) else None
    if rtype == "DOMAIN":
        v = val.lower()
        return (rtype, v) if is_valid_domain(v) else None
    if rtype == "DOMAIN-KEYWORD":
        return (rtype, val) if val else None
    if rtype == "USER-AGENT":
        return (rtype, val) if val else None
    if rtype in ("IP-CIDR", "IP-CIDR6"):
        try:
            net = ipaddress.ip_network(val, strict=False)
            norm_type = "IP-CIDR6" if net.version == 6 else "IP-CIDR"
            return (norm_type, str(net))
        except ValueError:
            return None
    if rtype == "IP-ASN":
        return (rtype, val) if val.isdigit() else None
    # 忽略 PROCESS-NAME / DOMAIN-WILDCARD / URL-REGEX 等跨端易不兼容或高耗时规则
    return None

def load_factory_file(path: Path) -> Tuple[Set[str], Set[str], List[Tuple[str, str]]]:
    """读取 factory/*.txt，返回 (suffixes, fulls, other_rules)"""
    suffixes: Set[str] = set()
    fulls: Set[str] = set()
    others: List[Tuple[str, str]] = []
    if not path.exists():
        return suffixes, fulls, others
    for line in path.read_text(encoding="utf-8").splitlines():
        parsed = normalize_rule_line(line)
        if not parsed:
            continue
        rtype, val = parsed
        if rtype == "DOMAIN-SUFFIX":
            suffixes.add(val)
        elif rtype == "DOMAIN":
            fulls.add(val)
        else:
            others.append((rtype, val))
    return suffixes, fulls, others

def load_custom_platform_sections() -> Dict[str, List[Tuple[str, str]]]:
    sections: Dict[str, List[Tuple[str, str]]] = {}
    cdir = FACTORY_DIR / "custom_platforms"
    if not cdir.exists():
        return sections
    for p in sorted(cdir.glob("*.txt")):
        cur: Optional[str] = None
        for line in p.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            if s.startswith("[") and s.endswith("]"):
                cur = s[1:-1].strip()
                sections.setdefault(cur, [])
                continue
            if cur is not None:
                parsed = normalize_rule_line(s)
                if parsed:
                    sections[cur].append(parsed)
    return sections

def prune_domain_suffixes(suffixes: Iterable[str]) -> Tuple[List[str], int]:
    """
    核心性能优化算法：后缀树剪枝。
    若父域名（如 example.com）已存在，则删除所有冗余子域名（如 a.example.com）。
    返回 (剪枝后有序列表, 被剪掉的冗余条数)。
    """
    unique = {d.lower() for d in suffixes if is_valid_domain(d)}
    # 按标签逆序排序：保证父域名严格排在其任意子域名之前
    rev_sorted = sorted(unique, key=lambda d: tuple(reversed(d.split("."))))
    kept: List[str] = []
    kept_set: Set[str] = set()
    pruned = 0
    for d in rev_sorted:
        parts = d.split(".")
        covered = False
        # 检查任意真后缀是否已在 kept_set 中
        for i in range(1, len(parts) - 1):
            parent = ".".join(parts[i:])
            if parent in kept_set:
                covered = True
                break
        if covered:
            pruned += 1
        else:
            kept.append(d)
            kept_set.add(d)
    kept.sort()
    return kept, pruned

def is_covered_by_suffix_set(domain: str, suffix_set: Set[str]) -> bool:
    if domain in suffix_set:
        return True
    parts = domain.split(".")
    for i in range(1, len(parts) - 1):
        if ".".join(parts[i:]) in suffix_set:
            return True
    return False

def apply_exclusions(
    suffixes: Set[str],
    fulls: Set[str],
    exc_suffixes: Set[str],
    exc_fulls: Set[str],
) -> Tuple[Set[str], Set[str]]:
    """剔除命中排除列表的域名（支持父域排除自动保护所有子域）"""
    clean_suffixes = {
        d for d in suffixes
        if not is_covered_by_suffix_set(d, exc_suffixes) and d not in exc_fulls
    }
    clean_fulls = {
        d for d in fulls
        if d not in exc_fulls and not is_covered_by_suffix_set(d, exc_suffixes)
    }
    return clean_suffixes, clean_fulls

def format_sr_rule(rtype: str, val: str, policy: str) -> str:
    if rtype in ("IP-CIDR", "IP-CIDR6"):
        return f"{rtype},{val},{policy},no-resolve"
    return f"{rtype},{val},{policy}"

def write_sgmodule(
    path: Path,
    name: str,
    desc: str,
    rules: Sequence[str],
    extra_sections: str = "",
) -> int:
    header = [
        f"#!name={name}",
        f"#!desc={desc}",
        f"#!homepage={HOMEPAGE}",
        "#!system=ios",
        "",
        "[Rule]",
    ]
    body = list(rules)
    content = "\n".join(header + body) + "\n"
    if extra_sections:
        content += "\n" + extra_sections.strip() + "\n"
    path.write_text(content, encoding="utf-8")
    return len(body)

def build_simple_module_rules(
    suffixes: Set[str],
    fulls: Set[str],
    others: Sequence[Tuple[str, str]],
    policy: str,
) -> Tuple[List[str], int]:
    pruned_suffixes, pruned_cnt = prune_domain_suffixes(suffixes)
    suffix_set = set(pruned_suffixes)
    # 已被 DOMAIN-SUFFIX 覆盖的精确 DOMAIN 同样剪掉
    pruned_fulls = sorted(d for d in fulls if not is_covered_by_suffix_set(d, suffix_set))
    pruned_cnt += len(fulls) - len(pruned_fulls)

    seen_other: Set[Tuple[str, str]] = set()
    ordered_others: List[Tuple[str, str]] = []
    for item in others:
        if item not in seen_other:
            seen_other.add(item)
            ordered_others.append(item)

    lines: List[str] = []
    for d in pruned_fulls:
        lines.append(format_sr_rule("DOMAIN", d, policy))
    for d in pruned_suffixes:
        lines.append(format_sr_rule("DOMAIN-SUFFIX", d, policy))
    for rtype, val in ordered_others:
        lines.append(format_sr_rule(rtype, val, policy))
    return lines, pruned_cnt

def validate_conf_file(path: Path) -> List[str]:
    errors: List[str] = []
    text = path.read_text(encoding="utf-8")
    section = ""
    groups: Set[str] = set()
    group_refs: List[Tuple[str, str]] = []

    for lineno, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("[") and s.endswith("]"):
            section = s[1:-1].strip()
            continue
        if section == "Proxy Group":
            if "=" not in s:
                errors.append(f"{path.name}:{lineno} 策略组缺少 '='")
                continue
            gname, rhs = [x.strip() for x in s.split("=", 1)]
            groups.add(gname)
            tokens = [t.strip() for t in rhs.split(",")]
            if tokens[0] not in ("select", "url-test", "fallback", "load-balance", "random"):
                errors.append(f"{path.name}:{lineno} 未知策略组类型: {tokens[0]}")
            for tok in tokens[1:]:
                if "=" in tok:
                    continue
                if tok not in BUILTIN_POLICIES:
                    group_refs.append((gname, tok))
        elif section == "Rule":
            parts = [p.strip() for p in s.split(",")]
            rtype = parts[0].upper()
            if rtype not in VALID_SR_RULE_TYPES:
                errors.append(f"{path.name}:{lineno} 非法规则类型: {rtype}")
                continue
            if rtype == "FINAL":
                policy = parts[1] if len(parts) > 1 else ""
            elif rtype in ("AND", "OR", "NOT"):
                policy = parts[-1]
            else:
                if len(parts) < 3:
                    errors.append(f"{path.name}:{lineno} 规则字段不足: {s}")
                    continue
                policy = parts[2]
            if policy not in BUILTIN_POLICIES and policy not in groups:
                errors.append(f"{path.name}:{lineno} 引用了未定义的策略组: '{policy}'")

    for gname, ref in group_refs:
        if ref not in groups:
            errors.append(f"{path.name}: 策略组 '{gname}' 引用了未定义子策略组 '{ref}'")
    return errors

def validate_module_file(path: Path, allowed_groups: Optional[Set[str]] = None) -> List[str]:
    errors: List[str] = []
    text = path.read_text(encoding="utf-8")
    if "#!name=" not in text or "[Rule]" not in text:
        errors.append(f"{path.name}: 缺少 #!name= 或 [Rule]")
        return errors
    in_rule = False
    seen_lines: Set[str] = set()
    rule_count = 0
    for lineno, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("[") and s.endswith("]"):
            in_rule = s == "[Rule]"
            continue
        if not in_rule:
            continue
        if s in seen_lines:
            errors.append(f"{path.name}:{lineno} 存在重复规则行: {s}")
            continue
        seen_lines.add(s)
        rule_count += 1
        parts = [p.strip() for p in s.split(",")]
        rtype = parts[0].upper()
        if rtype not in VALID_SR_RULE_TYPES:
            errors.append(f"{path.name}:{lineno} 非法规则类型: {rtype}")
            continue
        if rtype in ("AND", "OR", "NOT"):
            policy = parts[-1]
        elif rtype == "FINAL":
            policy = parts[1]
        else:
            if len(parts) < 3:
                errors.append(f"{path.name}:{lineno} 规则字段不足: {s}")
                continue
            policy = parts[2]
        valid_policies = BUILTIN_POLICIES | (allowed_groups or set())
        if policy not in valid_policies:
            errors.append(f"{path.name}:{lineno} 非法策略名: '{policy}'")
    if rule_count == 0:
        errors.append(f"{path.name}: 规则数为 0")
    return errors

def extract_groups_from_conf(path: Path) -> Set[str]:
    groups: Set[str] = set()
    in_pg = False
    for raw in path.read_text(encoding="utf-8").splitlines():
        s = raw.strip()
        if s.startswith("[") and s.endswith("]"):
            in_pg = s == "[Proxy Group]"
            continue
        if in_pg and "=" in s and not s.startswith("#"):
            groups.add(s.split("=", 1)[0].strip())
    return groups

def update_readme_stats(stats: dict) -> None:
    readme = ROOT / "README.md"
    if not readme.exists():
        return
    text = readme.read_text(encoding="utf-8")
    start_marker = "<!-- STATS:START -->"
    end_marker = "<!-- STATS:END -->"
    if start_marker not in text or end_marker not in text:
        return
    m = stats["modules"]
    block = "\n".join([
        start_marker,
        f"- **最后自动构建时间（北京时间）**：`{stats['updated_at_cst']}`",
        f"- **超精细分流大模块 (`ultra_pro_split.sgmodule`)**：`{m['ultra_pro_split']['rules']:,}` 条（剪枝去重 `{m['ultra_pro_split']['pruned']:,}` 条，体积 `{m['ultra_pro_split']['kb']} KB`）",
        f"- **轻量化零误杀去广告 (`sr_reject_lite` / `ultra_reject_lite`)**：`{m['sr_reject_lite']['rules']:,}` 条（体积 `{m['sr_reject_lite']['kb']} KB`，防爆 iOS 50MB 内存）",
        f"- **全量剪枝去广告 (`sr_reject_full.sgmodule`)**：`{m['sr_reject_full']['rules']:,}` 条（剪枝压缩 `{m['sr_reject_full']['pruned']:,}` 条，体积 `{m['sr_reject_full']['kb']} KB`）",
        f"- **国内直连模块 (`sr_direct_list.sgmodule`)**：`{m['sr_direct_list']['rules']:,}` 条（剪枝 `{m['sr_direct_list']['pruned']:,}` 条，体积 `{m['sr_direct_list']['kb']} KB`）",
        f"- **海外代理模块 (`sr_proxy_list.sgmodule`)**：`{m['sr_proxy_list']['rules']:,}` 条（剪枝 `{m['sr_proxy_list']['pruned']:,}` 条，体积 `{m['sr_proxy_list']['kb']} KB`）",
        end_marker,
    ])
    new_text = re.sub(
        re.escape(start_marker) + r".*?" + re.escape(end_marker),
        block,
        text,
        flags=re.S,
    )
    readme.write_text(new_text, encoding="utf-8")

def main() -> int:
    MODULES_DIR.mkdir(parents=True, exist_ok=True)
    cst = dt.timezone(dt.timedelta(hours=8))
    now_cst = dt.datetime.now(cst)
    stamp_full = now_cst.strftime("%Y-%m-%d %H:%M:%S")
    stamp_short = now_cst.strftime("%m-%d %H:%M")

    print(f"[1/5] 并发抓取核心上游规则源（共 {len(CORE_SOURCES)} 个）...")
    core_raw: Dict[str, str] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(fetch_url, urls, name): name for name, urls in CORE_SOURCES.items()}
        for fut in concurrent.futures.as_completed(futs):
            name = futs[fut]
            core_raw[name] = fut.result()
            print(f"  ✓ {name:18s} ({len(core_raw[name]):,} bytes)")

    # 收集超精细分流所有上游 URL
    ultra_tasks: Dict[str, List[str]] = {}
    for _, sources, _ in ULTRA_SPLIT_SPEC:
        for sname, rel in sources:
            ultra_tasks[sname] = bm7_urls(rel)

    print(f"[2/5] 并发抓取全流媒体与全平台细分规则源（共 {len(ultra_tasks)} 个）...")
    ultra_raw: Dict[str, str] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        futs = {ex.submit(fetch_url, urls, name): name for name, urls in ultra_tasks.items()}
        for fut in concurrent.futures.as_completed(futs):
            name = futs[fut]
            ultra_raw[name] = fut.result()
    print(f"  ✓ 已全部抓取 {len(ultra_raw)} 个细分平台规则集")

    print("[3/5] 清洗、冲突消解与后缀树剪枝...")
    dir_app_s, dir_app_f, dir_app_o = load_factory_file(FACTORY_DIR / "direct_append.txt")
    dir_exc_s, dir_exc_f, _ = load_factory_file(FACTORY_DIR / "direct_excludes.txt")
    prx_app_s, prx_app_f, prx_app_o = load_factory_file(FACTORY_DIR / "proxy_append.txt")
    prx_exc_s, prx_exc_f, _ = load_factory_file(FACTORY_DIR / "proxy_excludes.txt")
    rej_app_s, rej_app_f, rej_app_o = load_factory_file(FACTORY_DIR / "reject_append.txt")
    rej_exc_s, rej_exc_f, _ = load_factory_file(FACTORY_DIR / "reject_excludes.txt")
    custom_sections = load_custom_platform_sections()

    # ---------- A. 轻量化零误杀去广告（AWAvenue + Sukka reject-drop + 自定义追加 - 白名单排除） ----------
    awa_block, awa_allow = parse_adblock(core_raw["awavenue"])
    lite_s: Set[str] = set(awa_block) | rej_app_s
    lite_f: Set[str] = set(rej_app_f)
    lite_o: List[Tuple[str, str]] = list(rej_app_o)
    for line in core_raw["sukka_reject_drop"].splitlines():
        parsed = normalize_rule_line(line)
        if not parsed:
            continue
        if parsed[0] == "DOMAIN-SUFFIX":
            lite_s.add(parsed[1])
        elif parsed[0] == "DOMAIN":
            lite_f.add(parsed[1])
        else:
            lite_o.append(parsed)
    exc_rej_s = rej_exc_s | awa_allow
    lite_s, lite_f = apply_exclusions(lite_s, lite_f, exc_rej_s, rej_exc_f)
    reject_lite_rules, rej_lite_pruned = build_simple_module_rules(lite_s, lite_f, lite_o, "REJECT")
    ultra_reject_lite_rules, _ = build_simple_module_rules(lite_s, lite_f, lite_o, "🛡️ 广告拦截")

    # ---------- B. 全量深度去广告（AWAvenue + anti-AD + Loyalsoldier reject + Sukka - 白名单排除 + 剪枝） ----------
    anti_s, anti_f = parse_domain_list(core_raw["anti_ad"])
    loyal_rej_s, loyal_rej_f = parse_domain_list(core_raw["loyal_reject"])
    full_rej_s = lite_s | anti_s | loyal_rej_s
    full_rej_f = lite_f | anti_f | loyal_rej_f
    full_rej_o = list(lite_o)
    for line in core_raw["sukka_reject"].splitlines():
        parsed = normalize_rule_line(line)
        if not parsed:
            continue
        if parsed[0] == "DOMAIN-SUFFIX":
            full_rej_s.add(parsed[1])
        elif parsed[0] == "DOMAIN":
            full_rej_f.add(parsed[1])
        elif parsed[0] in ("IP-CIDR", "IP-CIDR6"):
            full_rej_o.append(parsed)
    full_rej_s, full_rej_f = apply_exclusions(full_rej_s, full_rej_f, exc_rej_s, rej_exc_f)
    reject_full_rules, rej_full_pruned = build_simple_module_rules(full_rej_s, full_rej_f, full_rej_o, "REJECT")

    # ---------- C. 国内直连模块（dnsmasq-china + dnsmasq-apple + Loyalsoldier direct - direct_excludes） ----------
    cn_s = parse_dnsmasq(core_raw["dnsmasq_china"]) | parse_dnsmasq(core_raw["dnsmasq_apple"])
    l_dir_s, l_dir_f = parse_domain_list(core_raw["loyal_direct"])
    direct_s = cn_s | l_dir_s | dir_app_s
    direct_f = l_dir_f | dir_app_f
    direct_s, direct_f = apply_exclusions(direct_s, direct_f, dir_exc_s, dir_exc_f)
    direct_rules, direct_pruned = build_simple_module_rules(direct_s, direct_f, dir_app_o, "DIRECT")

    # ---------- D. 海外代理模块（Loyalsoldier proxy + GFW + gfwlist + 全 AI + Apple AI + proxy_append - proxy_excludes） ----------
    l_prx_s, l_prx_f = parse_domain_list(core_raw["loyal_proxy"])
    l_gfw_s, l_gfw_f = parse_domain_list(core_raw["loyal_gfw"])
    gfw_s = parse_gfwlist(core_raw["gfwlist"])
    proxy_s = l_prx_s | l_gfw_s | gfw_s | prx_app_s
    proxy_f = l_prx_f | l_gfw_f | prx_app_f
    proxy_o = list(prx_app_o)
    # 合并所有 AI & Apple Intelligence 域名进通用代理模块
    for sec in ("OpenAI", "Claude", "Gemini", "OtherAI", "AppleAI"):
        for rtype, val in custom_sections.get(sec, []):
            if rtype == "DOMAIN-SUFFIX":
                proxy_s.add(val)
            elif rtype == "DOMAIN":
                proxy_f.add(val)
            else:
                proxy_o.append((rtype, val))
    proxy_s, proxy_f = apply_exclusions(proxy_s, proxy_f, prx_exc_s, prx_exc_f)
    proxy_rules, proxy_pruned = build_simple_module_rules(proxy_s, proxy_f, proxy_o, "PROXY")

    # ---------- E. 旗舰超精细分流单文件大模块（ultra_pro_split.sgmodule） ----------
    # 严格遵守策略优先级：高优先级组已认领的域名/规则，后续低优先级组不再重复覆盖！
    claimed_suffixes: Set[str] = set()
    claimed_fulls: Set[str] = set()
    claimed_others: Set[Tuple[str, str]] = set()
    ultra_rules: List[str] = []
    ultra_pruned = 0

    # 先注入最高优先级直连防误杀（captive.apple.com / chat1.jd.com / DoH 等）
    top_direct_rules = [
        ("DOMAIN", "captive.apple.com"),
        ("DOMAIN", "chat1.jd.com"),
        ("DOMAIN-SUFFIX", "juejin.cn"),
        ("DOMAIN-SUFFIX", "alidns.com"),
        ("DOMAIN-SUFFIX", "doh.pub"),
        ("DOMAIN-SUFFIX", "dns.pub"),
    ]
    for rtype, val in top_direct_rules:
        ultra_rules.append(format_sr_rule(rtype, val, "🎯 全球直连"))
        if rtype == "DOMAIN-SUFFIX":
            claimed_suffixes.add(val)
        elif rtype == "DOMAIN":
            claimed_fulls.add(val)

    # 先放行 AI/登录认证关键依赖，避免被 ultra_reject_lite 误杀
    for rtype, val, pol in [
        ("DOMAIN-SUFFIX", "challenges.cloudflare.com", "🚀 节点选择"),
        ("DOMAIN-SUFFIX", "auth0.com", "🚀 节点选择"),
        ("DOMAIN-SUFFIX", "arkoselabs.com", "💬 OpenAI"),
        ("DOMAIN-SUFFIX", "statsigapi.net", "💬 OpenAI"),
        ("DOMAIN-SUFFIX", "featuregates.org", "💬 OpenAI"),
        ("DOMAIN-SUFFIX", "livekit.cloud", "💬 OpenAI"),
    ]:
        ultra_rules.append(format_sr_rule(rtype, val, pol))
        claimed_suffixes.add(val)

    for policy, sources, sec_names in ULTRA_SPLIT_SPEC:
        grp_s: Set[str] = set()
        grp_f: Set[str] = set()
        grp_o: List[Tuple[str, str]] = []
        for sname, _ in sources:
            for line in ultra_raw[sname].splitlines():
                parsed = normalize_rule_line(line)
                if not parsed:
                    continue
                if parsed[0] == "DOMAIN-SUFFIX":
                    grp_s.add(parsed[1])
                elif parsed[0] == "DOMAIN":
                    grp_f.add(parsed[1])
                else:
                    grp_o.append(parsed)
        for sec in sec_names:
            for rtype, val in custom_sections.get(sec, []):
                if rtype == "DOMAIN-SUFFIX":
                    grp_s.add(val)
                elif rtype == "DOMAIN":
                    grp_f.add(val)
                else:
                    grp_o.append((rtype, val))

        # 若为 Apple 服务，显式排除已被 Apple Intelligence 认领的域名
        if policy == "🍎 Apple 服务":
            grp_s, grp_f = apply_exclusions(grp_s, grp_f, dir_exc_s, dir_exc_f)

        # 本组内剪枝
        pruned_s, p_cnt = prune_domain_suffixes(grp_s)
        ultra_pruned += p_cnt

        # 去掉已经被更高优先级策略组认领的完全相同规则（防止重复行与冲突）
        final_s = []
        for d in pruned_s:
            if d in claimed_suffixes:
                ultra_pruned += 1
            else:
                final_s.append(d)
                claimed_suffixes.add(d)

        grp_s_set = set(final_s)
        final_f = []
        for d in sorted(grp_f):
            if d in claimed_fulls or is_covered_by_suffix_set(d, grp_s_set):
                ultra_pruned += 1
            else:
                final_f.append(d)
                claimed_fulls.add(d)

        final_o = []
        for item in grp_o:
            if item in claimed_others:
                ultra_pruned += 1
            else:
                final_o.append(item)
                claimed_others.add(item)

        for d in final_f:
            ultra_rules.append(format_sr_rule("DOMAIN", d, policy))
        for d in final_s:
            ultra_rules.append(format_sr_rule("DOMAIN-SUFFIX", d, policy))
        for rtype, val in final_o:
            ultra_rules.append(format_sr_rule(rtype, val, policy))

    print("[4/5] 写出标准 .sgmodule 模块文件...")
    stats_modules = {}

    def record(key: str, path: Path, count: int, pruned: int) -> None:
        kb = round(path.stat().st_size / 1024, 1)
        stats_modules[key] = {"file": path.name, "rules": count, "pruned": pruned, "kb": kb}
        print(f"  ✓ {path.name:30s} rules={count:7,d}  pruned={pruned:6,d}  size={kb:7.1f} KB")

    p_lite = MODULES_DIR / "sr_reject_lite.sgmodule"
    c = write_sgmodule(
        p_lite,
        "去广告精简版 (零误杀·防爆内存)",
        f"Rules:{len(reject_lite_rules)} Updated:{stamp_short} Publisher:{PUBLISHER} | AWAvenue+Sukka 零误杀防爆内存",
        reject_lite_rules,
    )
    record("sr_reject_lite", p_lite, c, rej_lite_pruned)

    p_ulite = MODULES_DIR / "ultra_reject_lite.sgmodule"
    c = write_sgmodule(
        p_ulite,
        "去广告精简版 (旗舰策略组专用)",
        f"Rules:{len(ultra_reject_lite_rules)} Updated:{stamp_short} Publisher:{PUBLISHER} | 绑定「🛡️ 广告拦截」可一键开关",
        ultra_reject_lite_rules,
    )
    record("ultra_reject_lite", p_ulite, c, rej_lite_pruned)

    p_rfull = MODULES_DIR / "sr_reject_full.sgmodule"
    c = write_sgmodule(
        p_rfull,
        "去广告全量剪枝版 (深度拦截)",
        f"Rules:{len(reject_full_rules)} Updated:{stamp_short} Publisher:{PUBLISHER} | AWAvenue+anti-AD+Loyalsoldier 剪枝版",
        reject_full_rules,
    )
    record("sr_reject_full", p_rfull, c, rej_full_pruned)

    p_dir = MODULES_DIR / "sr_direct_list.sgmodule"
    c = write_sgmodule(
        p_dir,
        "国内直连列表 (DIRECT)",
        f"Rules:{len(direct_rules)} Updated:{stamp_short} Publisher:{PUBLISHER} | dnsmasq-china+Loyalsoldier (已排除Apple AI)",
        direct_rules,
    )
    record("sr_direct_list", p_dir, c, direct_pruned)

    p_prx = MODULES_DIR / "sr_proxy_list.sgmodule"
    c = write_sgmodule(
        p_prx,
        "海外代理列表 (PROXY)",
        f"Rules:{len(proxy_rules)} Updated:{stamp_short} Publisher:{PUBLISHER} | GFW+Loyalsoldier+全AI+AppleAI+TG IP",
        proxy_rules,
    )
    record("sr_proxy_list", p_prx, c, proxy_pruned)

    p_ultra = MODULES_DIR / "ultra_pro_split.sgmodule"
    c = write_sgmodule(
        p_ultra,
        "旗舰全流媒体与平台精细分流",
        f"Rules:{len(ultra_rules)} Updated:{stamp_short} Publisher:{PUBLISHER} | 50+源预合并剪枝 绑定36细分策略组",
        ultra_rules,
    )
    record("ultra_pro_split", p_ultra, c, ultra_pruned)

    # 写出两个实用通用增强小模块
    p_custom = MODULES_DIR / "sr_custom_override.sgmodule"
    custom_rules = [
        "DOMAIN,captive.apple.com,DIRECT",
        "DOMAIN,chat1.jd.com,DIRECT",
        "DOMAIN-SUFFIX,juejin.cn,DIRECT",
        "DOMAIN-SUFFIX,alidns.com,DIRECT",
        "DOMAIN-SUFFIX,doh.pub,DIRECT",
        "DOMAIN-SUFFIX,dns.pub,DIRECT",
    ]
    c = write_sgmodule(
        p_custom,
        "个人高优先级覆写 (请置顶)",
        f"Updated:{stamp_short} | 放在模块最顶部，用于最高优先级强制直连或代理微调",
        custom_rules,
    )
    record("sr_custom_override", p_custom, c, 0)

    p_quic = MODULES_DIR / "sr_quic_block.sgmodule"
    quic_rules = [
        "AND,((PROTOCOL,UDP),(DST-PORT,443)),REJECT-NO-DROP",
    ]
    c = write_sgmodule(
        p_quic,
        "屏蔽 HTTP3/QUIC (防油管断流)",
        f"Updated:{stamp_short} | 屏蔽 UDP 443 强制回退 TCP/HTTP2，缓解弱网下 YouTube 转圈卡顿",
        quic_rules,
    )
    record("sr_quic_block", p_quic, c, 0)

    print("[5/5] 严格语法与策略组引用一致性校验...")
    all_errors: List[str] = []
    for conf_path in sorted(CONFIG_DIR.glob("*.conf")):
        errs = validate_conf_file(conf_path)
        all_errors.extend(errs)
        print(f"  {'✓' if not errs else '✗'} 校验配置 {conf_path.name}: {len(errs)} 个错误")

    ultra_groups = extract_groups_from_conf(CONFIG_DIR / "sr_pro_split_hub.conf")
    for mod_path in sorted(MODULES_DIR.glob("*.sgmodule")):
        allowed = ultra_groups if mod_path.name.startswith("ultra_") else None
        errs = validate_module_file(mod_path, allowed_groups=allowed)
        all_errors.extend(errs)
        print(f"  {'✓' if not errs else '✗'} 校验模块 {mod_path.name}: {len(errs)} 个错误")

    if all_errors:
        print("\n校验失败，发现以下错误：")
        for e in all_errors[:30]:
            print("  -", e)
        return 1

    stats = {
        "updated_at_cst": stamp_full,
        "repository": GITHUB_REPO,
        "modules": stats_modules,
    }
    STATS_PATH.write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    update_readme_stats(stats)
    print(f"\n全部构建与校验通过！北京时间 {stamp_full}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
