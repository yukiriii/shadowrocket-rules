# 🚀 Shadowrocket 超精细分流配置与每日自动构建模块

学习并全面升级自 [GMOogway/shadowrocket-rules](https://github.com/GMOogway/shadowrocket-rules)：保留其**配置极简 + 规则模块化 + 防误杀工厂 + 每日自动更新**的核心优势，同时补齐了**开源 Python 自动构建引擎 + GitHub Actions 定时发布 + 全流媒体/全平台超精细独立分流 + 后缀树剪枝防爆 iOS 内存**！

## 📊 最新自动构建统计

<!-- STATS:START -->
- **最后自动构建时间（北京时间）**：`2027-01-02 10:23:27`
- **超精细分流大模块 (`ultra_pro_split.sgmodule`)**：`8,587` 条（剪枝去重 `338` 条，体积 `416.0 KB`）
- **轻量化零误杀去广告 (`sr_reject_lite` / `ultra_reject_lite`)**：`950` 条（体积 `38.7 KB`，防爆 iOS 50MB 内存）
- **全量剪枝去广告 (`sr_reject_full.sgmodule`)**：`246,296` 条（剪枝压缩 `2,225` 条，体积 `10024.9 KB`）
- **国内直连模块 (`sr_direct_list.sgmodule`)**：`108,413` 条（剪枝 `698` 条，体积 `3557.4 KB`）
- **海外代理模块 (`sr_proxy_list.sgmodule`)**：`26,789` 条（剪枝 `239` 条，体积 `903.0 KB`）
<!-- STATS:END -->

---

## ✨ 相比原仓库的 5 大核心升级

1. **全流媒体 & 全平台独立选节点（兼顾便利性）**：
   - 精炼设计 **10 个地区自动测速组 + 26 个高频业务策略组**，一屏易操作、绝不冗杂；
   - **流媒体全拆分**：YouTube、Netflix、Disney+、TikTok、Spotify、HBO/Prime/Hulu/Apple TV+、巴哈姆特 & 港澳台、日韩 ACG、其他海外影音、哔哩哔哩，全部可单独选地区组或具体单节点；
   - **AI 全拆分且默认避开香港**：OpenAI、Claude、Gemini（含 Antigravity/AI Studio）、其他 AI & Apple Intelligence，默认直通 `🌏 非港自动` 测速组，彻底防止 403/封号；
   - **高频平台全覆盖**：Telegram、社交平台（X/IG/FB/WhatsApp/Discord/Reddit/Line）、Google、GitHub & 开发者、跨境电商（Amazon/eBay/Shopify/Etsy/Temu）、支付与加密（PayPal/Stripe/Binance/OKX/Wise）、游戏平台（SteamCN 满速直连）、Microsoft、Apple；
   - **极简日常操作**：平时 90% 时间只需管最顶部的 `🚀 节点选择`（或直接用 `♻️ 自动选择`）；白名单/黑名单通过 `🐟 漏网之鱼` 一键切换；广告误杀通过 `🛡️ 广告拦截` 一键切 `DIRECT` 排查。
2. **极致防爆 iOS 50MB VPN 内存优化**：
   - 内置**域名后缀树剪枝（Suffix Pruning）**算法，自动剔除已被父域名覆盖的冗余子域；
   - 轻量化去广告模块（`AWAvenue` 秋风净网 + `Sukka` 精选 + 严格防误杀白名单）仅 **~930 条 / 40~50 KB**，比传统 20 万条去广告体积缩小 **99.5%**，彻底根治老机型小火箭闪退断网；
   - 旗舰自托管版将 85+ 上游规则在云端预合并为 **1 个 416 KB 的大模块**，手机端刷新只需 **2 次 HTTP 请求、1 秒完成**！
3. **100% 开源自动构建 + GitHub Actions 每天 06:00 自动更新**：
   - 纯 Python 3 标准库实现（零第三方依赖），推送到自己的 GitHub 仓库即可免费永久每日自动构建；
   - 随时修改 `factory/` 目录中的加减规则，提交即自动触发重构建并校验语法。
4. **完整 Apple Intelligence & 国产银行 App 兼容**：
   - 默认 `bypass-system = false` + `Apple Intelligence` 独立高优先级分流，确保 Siri ChatGPT 正常代理；
   - `skip-proxy` 预置国内网银/电网域名，配合小火箭 `设置 -> 代理 -> 代理类型 -> None` 解决银行 App 检测代理拒跑。
5. **内置严格语法与防误杀校验器**：
   - 每次构建自动校验所有 `.conf` 与 `.sgmodule` 的规则语法、策略组引用一致性、零重复行，校验失败绝不提交发布。

---

## ⚡ 快速导入（两种方式任选）

### 方式一：推送到自己的 GitHub，享极速 1 秒刷新 + 每日云端自动构建（⭐ 最推荐）

```bash
# 1. 把所有文件里的占位链接一键替换为你自己的 GitHub 仓库
python3 scripts/sync_repo_url.py <你的GitHub用户名> shadowrocket-rules

# 2. 推送到你新建的公开 GitHub 仓库（公开仓库可免翻墙走 jsDelivr 高速直连）
git init -b main
git add .
git commit -m "init: shadowrocket rules"
git remote add origin https://github.com/<你的GitHub用户名>/shadowrocket-rules.git
git push -u origin main
```

推送后，在 GitHub 仓库 `Settings -> Actions -> General -> Workflow permissions` 开启 `Read and write permissions` 即可永久自动每日构建！

在小火箭导入以下链接（jsDelivr 国内免代理直连；如需零延迟也可换为 `raw.githubusercontent.com`）：

- **配置文件（`配置 -> 右上角 +`）**：
  - 旗舰极速版：`https://cdn.jsdelivr.net/gh/yukiriii/shadowrocket-rules@main/config/sr_pro_split_hub.conf`
- **搭配模块（`配置 -> 模块 -> 右上角 +`，按从上到下顺序排列）**：
  1. （可选）个人置顶覆写：`https://cdn.jsdelivr.net/gh/yukiriii/shadowrocket-rules@main/modules/sr_custom_override.sgmodule`
  2. 精简零误杀去广告（绑定策略组）：`https://cdn.jsdelivr.net/gh/yukiriii/shadowrocket-rules@main/modules/ultra_reject_lite.sgmodule`
  3. 全流媒体与平台超精细大模块：`https://cdn.jsdelivr.net/gh/yukiriii/shadowrocket-rules@main/modules/ultra_pro_split.sgmodule`
  4. （可选）屏蔽 QUIC 防油管断流：`https://cdn.jsdelivr.net/gh/yukiriii/shadowrocket-rules@main/modules/sr_quic_block.sgmodule`

### 方式二：零部署直接体验（不想建 GitHub 仓库也能用 + 自动更新）

在 Mac 终端运行局域网一键导入服务：
```bash
python3 scripts/serve_import.py
```
按终端提示将 `config/sr_pro_split.conf` 导入小火箭即可！该配置内置的所有 `RULE-SET` / `DOMAIN-SET` 均直接指向国内直连高速 `cdn.jsdelivr.net` 与 `ruleset.skk.moe` 权威上游，小火箭开启自动更新即可持续同步最新规则。

### 方式三：GMOogway 原汁原味极简无策略组模式

如果你不想看到任何策略组，只想在首页选一个节点简单分流：
- **配置**：`config/sr_whitelist_tiny.conf`（白名单）或 `config/sr_blacklist_tiny.conf`（黑名单）
- **模块**（从上到下）：`sr_custom_override.sgmodule` → `sr_reject_lite.sgmodule`（或 `sr_reject_full.sgmodule`）→ `sr_proxy_list.sgmodule` → `sr_direct_list.sgmodule`

---

## 📖 详细文档

- [01 · 小火箭零基础导入与日常防坑指南](docs/01_import_and_setup.md)
- [02 · 双端全自动更新教程（GitHub Actions + 小火箭原生后台 + iOS 快捷指令）](docs/02_auto_update_guide.md)
- [03 · 全部 36 个策略组全景图与流媒体/AI 选点推荐](docs/03_proxy_groups_map.md)

## 📂 项目结构

- `config/`：4 套标准小火箭配置文件（旗舰零部署版、旗舰模块聚合极速版、极简白名单、极简黑名单）
- `modules/`：8 个自动构建的标准 `.sgmodule` 模块
- `factory/`：个人自定义规则工厂（随时增删直连/代理/去广告/防误杀/新平台域名）
- `scripts/`：零依赖 Python 构建引擎（`build_rules.py`）、一键改仓工具（`sync_repo_url.py`）、局域网快速导入工具（`serve_import.py`）
- `.github/workflows/update-rules.yml`：每天北京时间 06:00 自动拉取上游、构建校验并提交
