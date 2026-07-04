# Electrical Equipment B2B Lead Generation Toolkit

十通道海外电气设备客户开发工具包 — 为开关柜/变压器/配电柜等电气产品在海外市场寻找真实买家。

## 工具矩阵

| 脚本 | 功能 | 数据来源 |
|------|------|---------|
| `leadgen_orchestrator.py` | 主控：一键生成所有通道搜索查询 | 全部8通道 |
| `google_maps_leads.py` | Google Maps 获客 + 评分/活跃度过滤 | Google Maps web搜索 |
| `reddit_rfq_scraper.py` | Reddit/论坛 RFQ 采购信号监控 | Reddit, Quora, 行业论坛 |
| `email_finder.py` | 域名邮箱发现 + 格式猜测 + SMTP验证 | 网站/搜索引擎 |
| `cross_reference.py` | 多源交叉比对 + 置信度评分 | LinkedIn/海关/黄页/B2B |
| `mic_rfq_scraper.py` | Made-in-China.com 采购需求抓取 | 中国制造网 |

## 十通道获客体系

| # | 通道 | 来源 |
|---|------|------|
| 1 | B2B 询盘/RFQ | EC21, TradeKey, Global Sources, TradeWheel, MIC |
| 2 | 海关进口数据 | TradeInt (HS Code 反查进口商) |
| 3 | 展会参展商名录 | MEE Dubai, CWIEME Berlin, Electric Expo |
| 4 | LinkedIn 决策人 | Google site:linkedin.com 搜索 |
| 5 | 黄页/企业目录 | YellowPages UAE/US/Africa |
| 6 | Google Maps 地理获客 | 城市+产品关键词搜索 |
| 7 | Reddit/论坛 采购信号 | r/procurement, r/electricians 等 |
| 8 | 行业媒体/协会 | 电气行业协会会员名录 |
| 9 | 邮箱发现 | 域名模式猜测 + web搜索验证 |
| 10 | 交叉验证 | 多源比对公司真实性+活跃度 |

## 快速开始

```bash
# 安装依赖
pip install requests

# 查看支持的地区和产品
python leadgen_orchestrator.py --list-regions
python leadgen_orchestrator.py --list-products

# 生成搜索查询（UAE + switchgear）
python leadgen_orchestrator.py --region uae --product switchgear

# 生成搜索查询（Nigeria + transformer）
python leadgen_orchestrator.py --region nigeria --product transformer

# 交叉验证一个公司
python cross_reference.py --company "Danway Electrical & Mechanical Engineering LLC" --domain danwaygroup.com --country uae

# 邮箱发现
python email_finder.py --domain danwaygroup.com

# MIC 采购需求抓取
python mic_rfq_scraper.py --category electrical --limit 10
```

## 支持的地区

UAE, Saudi Arabia, Nigeria, Kenya, Ghana, Tanzania, South Africa, Egypt, Pakistan, Bangladesh, Indonesia, Vietnam, Philippines, USA

## 支持的产品线

Switchgear, Transformer, Circuit Breaker, Cable, Substation, Busbar, Meter Box (及通用 electrical equipment)

## 输出格式

每个发现的客户：
```
Lead #N: [公司名] [A/B/C/D 评级]
  来源: [通道名]
  决策人: [姓名] [职位]
  LinkedIn: [URL]
  邮箱: [email]
  电话: [phone]
  网站: [URL]
  交叉验证分: [0.0-1.0]
```

## 配合 Hermes Agent 使用

所有脚本设计为在 [Hermes Agent](https://github.com/NousResearch/hermes-agent) 的 `execute_code` 中运行，可利用其内置的 `web_search` 和 `web_extract` 工具绕过反爬限制。

## License

MIT
