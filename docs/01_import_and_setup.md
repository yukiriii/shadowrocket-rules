# 01 · 小火箭（Shadowrocket）导入与日常操作指南

本项目结合了 `GMOogway/shadowrocket-rules` 的**模块化自动构建**理念与**全流媒体/全平台超精细策略组分流**架构，为你提供 **3 种模式**，按自己习惯任选其一即可：

---

## 一、如何选择适合你的模式？（推荐对比）

| 模式 | 配置文件 | 搭配模块 | 适合人群 | 优势 |
| :--- | :--- | :--- | :--- | :--- |
| **⭐ 方案 A：旗舰自托管极速版（最推荐）** | `config/sr_pro_split_hub.conf` | `ultra_reject_lite.sgmodule` + `ultra_pro_split.sgmodule` | 想要**全流媒体与全平台独立选节点** + **1 秒极速刷新** + **自己掌控每日自动更新** | 仅 2 个 HTTP 请求、体积极小防爆内存、36 个细分策略组、可随时改 `factory/` |
| **🚀 方案 B：旗舰零部署即用版（最省事）** | `config/sr_pro_split.conf` | 无需额外模块（可选 `sr_quic_block.sgmodule`） | **不想建 GitHub 仓库**，想 10 秒直接导入手机就用上精细分流和自动更新 | 零部署，内置全部高可用 jsDelivr 上游实时规则集 |
| **⚡ 方案 C：GMOogway 极简无策略组版** | `config/sr_whitelist_tiny.conf`（或 `sr_blacklist_tiny.conf`） | `sr_reject_lite` + `sr_proxy_list` + `sr_direct_list` | 不需要按平台分开选节点，只想首页选一个节点简单分流 | 配置仅 25 行，极简清爽 |

---

## 二、快速导入步骤

### 方法 1：推送到自己的 GitHub 后远程导入（强烈推荐 · 永久外网自动更新）

1. 在 GitHub 上新建一个**公开（Public）仓库**（例如 `shadowrocket-rules`，公开仓库可直接免鉴权使用 `cdn.jsdelivr.net` 国内直连加速）。
2. 在本机终端执行：
   ```bash
   cd /Users/ge/.gemini/antigravity/scratch/shadowrocket-rules
   # 1. 一键替换所有文件里的仓库链接为你自己的 GitHub
   python3 scripts/sync_repo_url.py <你的GitHub用户名> shadowrocket-rules
   # 2. 初始化并推送到 GitHub
   git init -b main
   git add .
   git commit -m "init: 初始化小火箭超精细分流与自动构建规则"
   git remote add origin https://github.com/<你的GitHub用户名>/shadowrocket-rules.git
   git push -u origin main
   ```
3. 打开小火箭 App（iPhone / iPad / Mac）：
   - **导入配置**：底部 `配置` -> 右上角 `+` -> 粘贴配置链接并下载 -> 点击该配置 -> 选择 `使用配置`：
     - 旗舰极速版：`https://cdn.jsdelivr.net/gh/<你的用户名>/shadowrocket-rules@main/config/sr_pro_split_hub.conf`
   - **导入模块**：底部 `配置` -> `模块` -> 右上角 `+` -> 依次粘贴模块链接（**顺序很重要：模块优先级高于配置，上方模块高于下方模块**）：
     1. （可选）个人置顶覆写：`https://cdn.jsdelivr.net/gh/<你的用户名>/shadowrocket-rules@main/modules/sr_custom_override.sgmodule`
     2. 精简去广告（绑定策略组）：`https://cdn.jsdelivr.net/gh/<你的用户名>/shadowrocket-rules@main/modules/ultra_reject_lite.sgmodule`
     3. 全流媒体与平台超精细大模块：`https://cdn.jsdelivr.net/gh/<你的用户名>/shadowrocket-rules@main/modules/ultra_pro_split.sgmodule`
     4. （可选）屏蔽 QUIC 防油管断流：`https://cdn.jsdelivr.net/gh/<你的用户名>/shadowrocket-rules@main/modules/sr_quic_block.sgmodule`

> 💡 **小提示**：如果不走 jsDelivr 缓存（延迟约数小时），也可以将链接前缀换为 `https://raw.githubusercontent.com/<你的用户名>/shadowrocket-rules/main/...`（拉取时需已开启代理）。

### 方法 2：局域网一键导入体验（零 GitHub，直接用 `sr_pro_split.conf`）

如果你现在就想把配置导进 iPhone 立刻用，在 Mac 终端执行：
```bash
cd /Users/ge/.gemini/antigravity/scratch/shadowrocket-rules
python3 scripts/serve_import.py
```
确保 iPhone 与 Mac 连在同一个 Wi-Fi 下，按终端提示把 `http://<你的局域网IP>:8765/config/sr_pro_split.conf` 复制到小火箭 `配置 -> 右上角 +` 即可导入！
由于 `sr_pro_split.conf` 内部的全部 `RULE-SET` 和 `DOMAIN-SET` 均指向 `cdn.jsdelivr.net` 和 `ruleset.skk.moe` 远程上游，**导入后即可脱机使用，且每次刷新配置/开启后台自动更新都会拉取最新规则！**

---

## 三、必做基础设置与防坑指南

1. **解决银行 App / 网上国网检测代理拒绝运行**（学自 `GMOogway/shadowrocket-rules`）：
   - 打开小火箭 -> `设置` -> `代理` -> `代理类型` 从 `HTTP` 改为 **`None`**（即纯 TUN 模式）。
2. **开启 Apple Intelligence / Siri ChatGPT 扩展**：
   - 本项目所有配置均已默认设置 `bypass-system = false`，并已将 `guzzoni.apple.com`、`apple-cloudcompute.com` 等全部归入 `💻 其他 AI & Apple AI`（默认走 `🌏 非港自动`），确保不被国内直连截胡。
3. **防止 iPhone VPN 50MB 内存上限闪退**：
   - iOS 系统对 VPN Network Extension 强制限制约 50MB 内存。
   - **强烈推荐**使用默认的 `ultra_reject_lite.sgmodule` / `sr_reject_lite.sgmodule`（仅 ~1,000 条秋风+Sukka 高命中零误杀去广告，占用极低），仅在 6GB/8GB+ 内存的较新机型上按需开启 `sr_reject_full.sgmodule`。
4. **日常操作有多简单？**
   - 平时 **90% 的时间只需要在「🚀 节点选择」切换一次**（或者保持 `♻️ 自动选择` 完全不用管）；
   - AI（OpenAI / Claude / Gemini / Grok / Cursor / Apple AI）和 TikTok **默认自动避开香港节点**，开箱不 403；
   - 想给 YouTube / Netflix / Disney+ / 巴哈姆特 / Spotify / 跨境电商 / 加密货币 单独锁某个国家或单条专线节点，点进对应策略组：
     - 顶部直接选地区自动测速组（美/日/新/台/港/英欧/其他）；
     - 往下滑可直接勾选订阅里的任意单节点（已自动过滤“剩余流量/到期/官网”等垃圾条目）。
   - 想切换**白名单/黑名单**：只需点 `🐟 漏网之鱼`，选 `🚀 节点选择` 即白名单，选 `DIRECT` 即黑名单。
   - 怀疑网页被广告规则误杀：点 `🛡️ 广告拦截` 临时切 `DIRECT` 即可 1 秒排查。
