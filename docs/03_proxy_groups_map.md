# 03 · 全部 36 个策略组全景图与节点选择推荐

本套旗舰配置在**极细粒度分流**与**手机端一屏操作便利性**之间做了黄金平衡：共设 **10 个地区自动组 + 26 个高频业务策略组**。

---

## 一、总控与地区自动测速组（10 组）

| 策略组 | 类型 | 作用说明 |
| :--- | :--- | :--- |
| `🚀 节点选择` | `select` | **日常总开关**：未单独指定地区的平台默认跟随此组，平时只需改它即可联动全局 |
| `♻️ 自动选择` | `url-test` | 自动测速全部可用节点（已正则过滤“到期/剩余流量/官网/套餐”等垃圾节点） |
| `🌏 非港自动` | `url-test` | **AI / TikTok 神器**：自动测速并严格排除所有香港节点，彻底杜绝 OpenAI/Claude/Gemini/TikTok 403 |
| `🇭🇰 香港节点` | `url-test` | 自动筛选香港节点最低延迟 |
| `🇹🇼 台湾节点` | `url-test` | 自动筛选台湾节点最低延迟 |
| `🇯🇵 日本节点` | `url-test` | 自动筛选日本节点最低延迟 |
| `🇸🇬 新加坡节点` | `url-test` | 自动筛选新加坡节点最低延迟 |
| `🇺🇸 美国节点` | `url-test` | 自动筛选美国节点最低延迟 |
| `🇪🇺 英欧节点` | `url-test` | 自动筛选英/德/法/荷/瑞士/瑞典/意/西/爱尔兰/波兰等欧洲节点 |
| `🌐 其他地区` | `select` | 自动汇集加拿大、澳洲、韩国、土耳其、阿根廷、印度、巴西等低价区/小众地区单节点 |

---

## 二、🎬 流媒体独立分流组（10 组）

| 策略组 | 覆盖平台 | 默认路由 | 选点建议 |
| :--- | :--- | :--- | :--- |
| `📹 YouTube` | YouTube、YouTube Music | `🚀 节点选择` | 低延迟港/日/新，或切无广告地区（如其他地区小众节点） |
| `🎥 Netflix` | Netflix 全站与 CDN | `🚀 节点选择` | 优先新加坡 / 台湾 / 日本 / 美国原生解锁节点 |
| `🏰 Disney+` | Disney+、Hotstar | `🚀 节点选择` | 优先新加坡 / 台湾 / 美国 / 香港解锁节点 |
| `🎵 TikTok` | TikTok 国际版 | `🌏 非港自动` | **必须避开香港**，推荐日/美/新/台（组内已自动隐藏香港单节点） |
| `🎧 Spotify` | Spotify 音乐 | `🚀 节点选择` | 按账号归属区选节点，或保持默认 |
| `🟣 HBO & Prime` | HBO / Max、Prime Video、Hulu、Paramount+、Peacock、Discovery+、Apple TV+ | `🚀 节点选择` | 欧美大屏流媒体，推荐 `🇺🇸 美国节点` 或 `🇸🇬 新加坡节点` |
| `📺 巴哈姆特 & 港澳台` | 巴哈姆特动画疯、ViuTV、TVB、MyTVSuper、KKTV、LineTV、LiTV、B站国际版、爱奇艺国际、WeTV | `🇹🇼 台湾节点` | 看动画疯锁 `🇹🇼 台湾节点`，看 Viu/TVB 可切 `🇭🇰 香港节点` |
| `🇯🇵 日韩流媒体 & ACG` | Niconico、AbemaTV、DMM、Pixiv、Crunchyroll、Twitch | `🇯🇵 日本节点` | 默认日本节点即完美解锁 |
| `🌏 其他海外影音` | BBC iPlayer、DAZN、Vimeo、SoundCloud、Deezer、Tidal、GlobalMedia | `🚀 节点选择` | 看 BBC 切 `🇪🇺 英欧节点`（英国） |
| `📺 哔哩哔哩` | 哔哩哔哩（国内） | `DIRECT` | 默认直连满速不耗流量；追港澳台番剧一键切 `🇭🇰 香港` 或 `🇹🇼 台湾` |

---

## 三、🤖 AI 人工智能独立分流组（4 组 · 全自动避开香港）

| 策略组 | 覆盖平台 | 默认路由 | 选点建议 |
| :--- | :--- | :--- | :--- |
| `💬 OpenAI` | ChatGPT、OpenAI API、Sora、oaiusercontent | `🌏 非港自动` | 推荐美国 / 日本 / 新加坡 / 台湾纯净节点 |
| `🧠 Claude` | Claude.ai、Anthropic API | `🌏 非港自动` | 风控较严，建议固定 `🇺🇸 美国节点` 或 `🇪🇺 英欧节点` 单一纯净节点 |
| `✨ Gemini` | Gemini、Google AI Studio、Antigravity、NotebookLM、DeepMind | `🌏 非港自动` | 推荐 `🇺🇸 美国节点` 或 `🇯🇵 日本节点` |
| `💻 其他 AI & Apple AI` | Grok/xAI、Cursor、GitHub Copilot、Windsurf、Perplexity、Poe、Midjourney、HuggingFace、ElevenLabs、Suno、**Apple Intelligence / Siri** | `🌏 非港自动` | 推荐 `🇺🇸 美国节点`（Apple Intelligence 与 Grok 最稳） |

---

## 四、🌐 高频平台独立分流组（9 组）

| 策略组 | 覆盖平台 | 默认路由 | 选点建议 |
| :--- | :--- | :--- | :--- |
| `✈️ Telegram` | Telegram 全部域名 + 完整 IP 段 + ASN | `🚀 节点选择` | 推荐 `🇸🇬 新加坡`（TG DC5 机房就在新加坡，消息秒发）或 `🇭🇰 香港` |
| `🐦 社交平台` | X (Twitter)、Instagram、Threads、Facebook、WhatsApp、Discord、Reddit、Line、LinkedIn、Pinterest | `🚀 节点选择` | 刷图视频快选港/日/新，Line 优先日/台 |
| `🔍 Google 服务` | Google 搜索、Drive、Voice、Play、Gmail、FCM | `🚀 节点选择` | 若避免 Google 频繁弹人机验证，可固定纯净美/日/新节点 |
| `🐙 GitHub & 开发者` | GitHub、GitLab、Cloudflare、Docker、Vercel、Supabase、Notion、Figma、Dropbox、NPM、PyPI、JetBrains、Canva、Speedtest | `🚀 节点选择` | 推荐低延迟港/日/新 |
| `🛒 跨境电商` | Amazon、eBay、Shopify、Etsy、Temu、Shein、Walmart、Mercari、Faire | `🚀 节点选择` | 调研美国站切 `🇺🇸 美国节点`，调研日本煤炉切 `🇯🇵 日本节点` |
| `💳 支付与加密` | PayPal、Stripe、Wise、Binance、OKX、Coinbase、Bybit、TradingView、Crypto | `🇸🇬 新加坡节点` | 强烈建议锁定**单一固定节点**防账号风控；交易所避开美/港受限区 |
| `🎮 游戏平台` | Steam、PlayStation、Xbox、Nintendo、Epic、Blizzard、EA、Ubisoft、Riot、HoYoverse（SteamCN 下载自动满速直连） | `🚀 节点选择` | 选低延迟且支持 UDP 的港/日/台/新节点 |
| `🪟 Microsoft` | Microsoft、OneDrive、Bing、Teams、Edge | `DIRECT` | 默认直连；若 OneDrive 或 Bing 抽风可一键切代理 |
| `🍎 Apple 服务` | Apple、iCloud、App Store、TestFlight（已排除 Apple TV+ 和 Apple Intelligence 绝不冲突） | `DIRECT` | 默认直连满速下载；访问美/日区商店慢时一键切对应地区 |

---

## 五、🛡️ 拦截与基础路由组（3 组）

| 策略组 | 选项 | 便利操作 |
| :--- | :--- | :--- |
| `🛡️ 广告拦截` | `REJECT` / `REJECT-DROP` / `DIRECT` | 发现极少数网页异常时一键切 `DIRECT` 即可确认是否广告误杀 |
| `🎯 全球直连` | `DIRECT` / `🚀 节点选择` | 局域网、国内域名、SteamCN、国内 IP 默认全直连 |
| `🐟 漏网之鱼` | `🚀 节点选择` / `DIRECT` / `♻️ 自动选择` ... | **一键切换黑白名单**：选 `🚀 节点选择` = 白名单模式；选 `DIRECT` = 黑名单模式 |
