---
name: overseas-lead-generation
description: 十通道海外电气客户开发——LinkedIn/海关/展会/黄页/B2B/Google Maps/阿里/冷邮件+深度调研。按目标市场/产品线搜索真实买家，输出公司名+决策人+LinkedIn+邮箱。
version: 2.1.0
---

# 海外电气客户开发 — 十通道获客体系

> v2.1 新增：Google Maps 地理获客 + 扩充免费B2B平台 + 开源工具集成

## 十通道总览

| # | 通道 | 数据来源 | 工具 | 产出质量 |
|---|------|---------|------|---------|
| 1 | B2B询盘/RFQ | MIC, EC21, TradeKey, Global Sources, TradeWheel, B2BMAP, Globy | web_extract + 脚本 | 公司+需求+国家 |
| 2 | 海关数据 | TradeInt, Eximpedia, Seair | web_search + web_extract | 真实进口商+HS编码 |
| 3 | 展会名录 | MEE, CWIEME, Electric Expo, Data Center World | web_search + web_extract | 公司名+展位号 |
| 4 | LinkedIn决策人 | Google site:linkedin.com | web_search | 决策人+职位+链接 |
| 5 | 黄页/企业目录 | YellowPages (US/UAE/Africa/MENA), Business-YellowPages | web_search + web_extract | 公司+电话+地址 |
| 6 | Google Maps地理获客 | Google Maps 搜索结果 | web_search + 可引入OSS工具 | 本地电气分销商+电话+网站 |
| 7 | 行业媒体/协会 | 电气行业协会会员名录、杂志 | web_search | 公司+人物 |
| 8 | 免费邮箱发现 | GitHub开源工具 (hunter.io替代) | 脚本/Python CLI | 公司邮箱验证 |
| 9 | 冷邮件+深度调研 | 对已发现目标的深度挖掘 | company-deep-research skill | 全维度画像+邮箱 |
| 10 | 阿里国际站(已有) | Alibaba询盘 | 阿里后台 | 直接询盘 |

## 触发条件

- 用户说"找客户"、"开发客户"、"获客"、"leads generation"
- 用户指定目标市场（国家/地区）找电气买家
- 用户想搜索特定产品线的海外买家

## 输入参数

每次执行前确认（不主动问，从上下文提取，缺什么补什么）：

- **目标产品**：switchgear / transformer / circuit breaker / distribution panel / cable / 等
- **目标市场**：国家或地区（UAE, Saudi Arabia, Nigeria, Kenya, USA, Southeast Asia...）
- **渠道选择**：all（默认全部）或指定某几个
- **产出数量**：默认每通道5-10条

## 通道详解

---

### 通道1：B2B询盘/RFQ（多平台）

**平台及URL：**
| 平台 | URL | 特点 |
|------|-----|------|
| Made-in-China RFQ | sourcing.made-in-china.com/suppliers.html | 已有脚本 mic_rfq_scraper.py |
| EC21 Buying Leads | importer.ec21.com/buyers.html | 可按分类浏览 |
| TradeKey | tradekey.com | 注册后可见买家 |
| Global Sources | globalsources.com | 香港B2B，侧重品质 |
| TradeWheel | tradewheel.com | 快速增长的全球B2B，免费注册 |
| B2BMAP | b2bmap.com | 全球B2B连接平台，免费 |
| Globy | globy.com | B2B批发全球贸易平台 |
| GlobalTradePlaza | globaltradeplaza.com | ISO认证B2B平台 |
| 1688.com | 1688.com | 阿里内贸版，需中文，价格最低 |

**搜索模板：**
```
# 多B2B平台并行搜索
site:ec21.com OR site:tradekey.com electrical switchgear "buying lead"
"buying request" electrical site:globalsources.com
site:tradewheel.com "electrical" switchgear
site:b2bmap.com electrical switchgear
```--|-----|------|
| Made-in-China RFQ | sourcing.made-in-china.com/suppliers.html | 已有脚本 mic_rfq_scraper.py |
| EC21 Buying Leads | importer.ec21.com/buyers.html | 可按分类浏览 |
| TradeKey | tradekey.com | 注册后可见买家 |
| Global Sources | globalsources.com | 香港B2B，侧重品质 |
| TradeWheel | tradewheel.com | 快速增长的全球B2B，免费注册 |
| B2BMAP | b2bmap.com | 全球B2B连接平台，免费 |
| Globy | globy.com | B2B批发全球贸易平台 |
| GlobalTradePlaza | globaltradeplaza.com | ISO认证B2B平台 |
| 1688.com | 1688.com | 阿里内贸版，需中文，价格最低 |

**搜索模板：**
```
# 多B2B平台并行搜索
site:ec21.com OR site:tradekey.com electrical switchgear "buying lead"
"buying request" electrical site:globalsources.com
site:tradewheel.com "electrical" switchgear
site:b2bmap.com electrical switchgear
```

---

### 通道2：海关数据（进口商发现）

**可用平台：**

| 平台 | URL | 免费程度 |
|------|-----|---------|
| TradeInt | tradeint.com | HS Code查询免费，部分买家可见 |
| Eximpedia | eximpedia.app | 免费预览 |
| Seair | seair.co.in | 付费但可搜US数据 |
| UN Comtrade | comtrade.un.org | 纯统计数据，不显示公司名 |

**电气产品关键HS编码：**
| HS Code | 产品 |
|---------|------|
| 8537.10 | 配电柜/控制柜 (Switchgear/Control panels ≤1000V) |
| 8535.10 | 高压熔断器 |
| 8535.30 | 隔离开关 |
| 8536.20 | 断路器 (Circuit breakers) |
| 8536.50 | 开关 (Switches) |
| 8504.21/22/23 | 变压器 (Transformers) |
| 8544.20 | 同轴电缆 |
| 8544.42 | 带接头电缆 ≤1000V |
| 8537.20 | 高压开关柜 >1000V |
| 8538.90 | 配电柜零件 |

**搜索模板（按目标国家）：**
```
# TradeInt HS Code查询
site:tradeint.com "<HS_CODE>" <target_country> buyer importer

# 通用海关进口商搜索
"<country>" "import" "switchgear" OR "transformer" "customs data" buyer
"<country>" electrical equipment importer "bill of lading"
"top importers" electrical equipment <country>
```

**示例查询：**
```
site:tradeint.com 8537.10 nigeria
site:tradeint.com 8536.20 uae importer
"kenya" "electrical equipment" importer "customs data"
"saudi arabia" "switchgear" importers list
```

---

### 通道3：展会名录（参展商=潜在客户）

**全球核心电气展会：**

| 展会 | 地点 | 时间 | 参展商查询 |
|------|------|------|-----------|
| Middle East Energy (MEE) | Dubai, UAE | 2026.09 | middleeast-energy.com |
| CWIEME Berlin | Berlin, Germany | 2026 已办 | berlin.cwiemeevents.com |
| Electric Expo | Philadelphia, USA | 2026.10 | electricexpo.org |
| Data Center World | USA | 2026 | exhibitors.datacenterworld.com |
| Hannover Messe | Hannover, Germany | 2026 | hannovermesse.de |
| Elenex / Middle East Electricity | Dubai | 年度 | — |
| Africa Energy Forum | 轮换 | 年度 | — |
| Power-Gen International | 轮换 | 年度 | — |

**执行方式：**
```bash
# 搜索展会参展商名录
web_search("site:middleeast-energy.com exhibitor list 2026 switchgear transformer")
web_search("site:berlin.cwiemeevents.com exhibitors transformer")
web_extract(urls=["https://www.middleeast-energy.com/en/visit/exhibitor-directory.html"])

# 通用搜索模板
"exhibitor list" "electrical" <trade_show_name> 2026
site:<expo_website> exhibitor directory
```

**后续处理：**
- 提取公司名 → 对每个公司跑通道4（LinkedIn搜人）+ 通道7（深度调研）
- 展会参展商 = 已验证有采购/销售意向的公司

---

### 通道4：LinkedIn决策人搜索

**通过Google搜索LinkedIn（绕过LinkedIn限制）：**

```bash
# 按职位+行业搜索决策人
site:linkedin.com/in "procurement manager" electrical <country>
site:linkedin.com/in "purchasing manager" switchgear OR transformer
site:linkedin.com/in "supply chain manager" "electrical equipment" <country>
site:linkedin.com/in "CEO" OR "director" "electrical distribution" <city>

# 按公司搜索LinkedIn页面
site:linkedin.com/company "electrical equipment" <country> distributor
site:linkedin.com/company switchgear manufacturer <country>

# 找公司邮箱
"@<domain>" email contact procurement
"<company_name>" "email" "@" contact
```

**决策人关键词（英文）：**
- Procurement Manager / Purchasing Manager / Sourcing Manager
- Supply Chain Director / VP Supply Chain
- Technical Director / Engineering Manager
- CEO / Managing Director / General Manager（中小企业）
- Project Manager / Project Director（项目型采购）

**决策人关键词（按语言）：**
- 西语：Gerente de Compras, Director de Adquisiciones
- 法语：Responsable Achats, Directeur des Achats
- 葡语：Gerente de Compras, Diretor de Suprimentos
- 阿拉伯语：مدير المشتريات

---

### 通道5：黄页/企业目录

**可用平台：**

| 平台 | URL | 覆盖 |
|------|-----|------|
| Yellow Pages USA | yellow-pages.us.com | 美国各州 |
| Yellow Pages UAE | yellowpages-uae.com | 阿联酋 |
| Africa Yellow Pages | africayellowpagesonline.com | 非洲全境 |
| Country Yellow Pages | countryyellowpages.net | 全球 |
| Business Yellow Pages | business-yellowpages.com | 全球100万+企业 |

**搜索模板：**
```
# 黄页直达
site:yellowpages-uae.com "electrical" OR "switchgear" OR "distribution panel"
site:africayellowpagesonline.com "electrical equipment" <country>
site:yellow-pages.us.com electrical equipment supplier <state>
site:business-yellowpages.com electrical switchgear transformer

# Google通用 — 国家+目录+行业
"<country> yellow pages" "electrical" distributor
"<country> business directory" electrical equipment suppliers
"electrical contractors" directory <city> <country>
```

---

### 通道6：Google Maps 地理获客 (NEW)

**原理：** Google Maps 是全球最大的本地企业数据库。搜索 "[产品] near [城市/国家]" 直接找到本地电气分销商、承包商、面板制造商。

**搜索模板（Hermes 直接可用）：**
```
# 按城市+产品搜索
"switchgear" "Dubai" "google maps" business
"electrical distributor" "Lagos" Nigeria company
"distribution panel" "Nairobi" Kenya supplier
"electrical equipment" "Riyadh" Saudi Arabia company

# 搜索结果通常会包含公司名+电话+网站
site:google.com/maps "electrical switchgear" <city>
"<city>" "electrical contractor" "phone" "website"

# 找特定区域电气企业
"electrical panel builder" <city> <country> company
"LV switchgear" manufacturer <country> location
```

**可集成的开源工具：**

| 工具 | Stars | 说明 |
|------|-------|------|
| omkarcloud/google-maps-scraper | 2.8K+ | 最热门Maps抓取器，50+数据点含邮箱+电话 |
| gosom/google-maps-scraper | 高 | CLI + Web UI + REST API，真正开源 |
| kaymen99/google-maps-lead-generator | 新 | Serper API + AI增强，50x便宜 |

**注意：** 这些工具需要本地Python环境，Hermes暂时不能直接运行。可作为 **计划引入** 的外部脚本。当前可先用 `web_search` 手动搜。

---

### 通道7：行业媒体/协会

```
# 行业协会
"electrical contractors association" <country> member directory
"electrical distributors association" member list
"power and energy association" <country> "members"

# 行业媒体
site:electricalreview.co.uk company profile
site:tdworld.com "utility" directory <region>
site:power-technology.com buyers guide electrical
```

---

### 通道8：免费邮箱发现 (NEW)

**免费邮箱查找工具/API（无月费）：**

| 工具 | 类型 | 免费额度 | 说明 |
|------|------|---------|------|
| Hunter.io | API | 25次/月 | 域名→邮箱格式猜测 |
| Tomba | API | 25次/月 | 域名搜索+验证 |
| Snov.io | API | 50信用/月 | 域搜索+单邮箱验证 |
| findemail.io (GitHub) | CLI脚本 | 无限 | Python开源邮箱爬虫 |
| email-crawler (GitHub) | 脚本 | 无限 | 从网站爬取所有邮箱 |

**Hermes 内用 web_search 找邮箱：**
```
# 已知公司名，搜公开邮箱
"@<domain>" email contact
"<company_name>" "@gmail.com" OR "@yahoo.com" electrical
"<company_name>" "info@" OR "sales@" OR "procurement@"

# 邮箱格式猜测（已知公司域名）
site:<domain> "@<domain>" 
```

**可集成的开源邮箱工具：**
- `github.com/nOOBIE-nOOBIE/Email-Crawler-Lead-Generator` — Python，爬取网站所有邮箱→CSV
- `github.com/PaulleDemon/Email-automation` — 开源冷邮件发送工具
- Tomba API 集成：`curl https://api.tomba.io/v1/domain-search?domain=<domain>` (需免费API key)

---

### 通道9：冷邮件+深度调研（company-deep-research）

对前6通道发现的**高分目标公司**触发此通道：

```
加载 company-deep-research skill
输入：公司名 + 域名 + 国家 + 已知邮箱
输出：完整画像 + 联系方式 + 接触策略
```

**触发条件：**
- 前6通道中标记为高价值的目标
- 用户指定某公司要深挖
- 需要写个性化开发信时

---

### 通道8：阿里国际站（已有，不变）

阿里国际站后台询盘管理。Hermes 不直接操作，用户自行处理。

---

## 多通道联合搜素 — 一键搜索模板

当用户说"找XX国家XX产品的客户"，并行执行以下搜索：

```bash
# === 按目标市场+产品复制此模板 ===
# 假设：UAE, switchgear / distribution panel

# 1. B2B询盘
"UAE" "switchgear" "buying lead" site:ec21.com OR site:tradekey.com

# 2. 海关数据
site:tradeint.com 8537 <uae OR dubai> electrical
"uae" switchgear importer customs data

# 3. 展会
site:middleeast-energy.com 2026 exhibitor switchgear

# 4. LinkedIn决策人
site:linkedin.com/in "procurement manager" electrical uae OR dubai

# 5. 黄页
site:yellowpages-uae.com "electrical" switchgear OR "distribution panel"

# 6. MIC RFQ
# 脚本: python mic_rfq_scraper.py --category electrical --limit 10
```

## 结构化输出格式

每个发现的客户整理为此格式：

```
## Lead #[N]: [公司名]
- **来源**: [B2B/海关/展会/LinkedIn/黄页]
- **国家**: 
- **公司名**: 
- **决策人**: [姓名] [职位]
- **LinkedIn**: [个人链接] | [公司链接]
- **邮箱**: [如有]
- **电话**: [如有]
- **网站**: 
- **产品需求**: [具体描述]
- **信号强度**: A/B/C/D
- **备注**: [跟进建议]
```

## 优先级打分规则

| 等级 | 条件 |
|------|------|
| A (热) | 有公司+决策人+邮箱+明确需求信号 |
| B (温) | 有公司+至少联系人线索+合理市场需求 |
| C (潜) | 有公司名，缺决策人/邮箱 |
| D (冷) | 仅公司名，信息极少 |

## 执行规则

1. **默认全通道**：用户不指定渠道时，并行跑1-5通道（B2B+海关+展会+LinkedIn+黄页），通道6按需，通道7对高分目标触发
### 通道10：阿里国际站（已有，不变）

阿里国际站后台询盘管理。Hermes 不直接操作，用户自行处理。

---

## 开源工具推荐（待集成）

以下为评估后**最适合引入当前工作流**的开源方案：

### 最高优先级 ⭐⭐⭐

| 项目 | Stars | 功能 | 引入方式 |
|------|-------|------|---------|
| **omkarcloud/google-maps-scraper** | 2.8K+ | Google Maps批量抓取：50+数据点含邮箱/电话/社媒 | pip install 后做Hermes脚本 |
| **eracle/OpenOutreach** | 高 | LinkedIn发现+邮件外联，自托管 | 需LinkedIn账号+BetterContact API |

### 中优先级 ⭐⭐

| 项目 | 功能 | 原因 |
|------|------|------|
| **gosom/google-maps-scraper** | CLI+Web UI+REST API，真正免费开源 | 比omkarcloud更开放 |
| **email-finder (GitHub topics)** | 从域名/网站爬邮箱 | 补充邮箱数据 |
| **kaymen99/sales-outreach-automation-langgraph** | AI agents自动研究+外联 | 需要LangGraph+OpenAI |

### 低优先级/参考 ⭐

| 项目 | 说明 |
|------|------|
| **Wikkiee/LeadGenPy** | Google Maps→Lead，需OpenAI |
| **PaulleDemon/Email-automation** | 开源冷邮件发送 |
| **sales-skills/sales** | Claude Code销售技能集，可参考设计 |

---

## 更新日期

2026-07-04 v2.1：新增Google Maps地理获客+免费邮箱发现通道；扩充B2B平台列表(TradeWheel/B2BMAP/Globy/GlobalTradePlaza/1688)；开源工具评估+推荐；v2.2：五脚本体系(leadgen_orchestrator/google_maps_leads/reddit_rfq_scraper/email_finder/cross_reference) | 十通道全面覆盖
