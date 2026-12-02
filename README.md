# paper-fetcher（内蒙古大学版）

给一个 DOI 或 arXiv 编号，把论文全文抓下来、提取成纯文本、PDF 存到本地。

同时提供 **命令行** 和 **MCP Server**（可接入 Claude、DeepSeek Harness 等支持 MCP 的客户端），让 AI 直接帮你取文献。

> 基于 [fermionoid/paper-fetcher](https://github.com/fermionoid/paper-fetcher) 改造。
> 原版围绕香港大学的 EZproxy 编写，本项目重写了整个机构访问层，适配内蒙古大学的 **CARSI 联邦认证**。

---

## 特点

- **四层获取策略**：开放获取 → 机构订阅 → JS 渲染 → 元数据兜底
- **无需 selenium / chromedriver**：直接通过 Chrome DevTools 协议驱动本机已装的 Edge
- **CARSI 机构认证**：一次登录，复用校园订阅权限
- **自动绕过坏代理**：本地代理常把学术站点的 TLS 重置，工具会自动改走直连
- **本地缓存 + PDF 落盘**
- **65 个单元测试**
- 兼容 Python 3.10+，Windows / macOS / Linux

---

## 工作原理

```
1. 开放获取     Unpaywall → arXiv            免费，无需登录
2. 出版商 PDF   用你的 CARSI cookie 直接下   需先登录
3. JS 渲染      ScienceDirect 这类页面用无头浏览器渲染
4. 元数据兜底   Semantic Scholar              至少给你标题和摘要
```

第 2 步的关键：CARSI 登录后，**出版商在自己的域名上设置 session cookie**。拿到 cookie 后，普通 HTTPS 请求就能下载 PDF，不需要任何网址改写——这是 CARSI 与 EZproxy 最本质的区别，也让实现简单得多。

---

## 安装

```bash
git clone <本仓库地址>
cd paper-fetcher-imu

# 方式一：一键安装（Windows）
install.bat

# 方式二：手动
python -m pip install -r requirements.txt
python -m pip install -e . --no-deps
```

需要 **Python 3.10+**，以及 **Edge 或 Chrome**（用于机构登录和 JS 渲染）。

> 如果 `paper-fetcher` 命令没能注册（受管环境常见），用等价的启动器：
> ```bash
> python pf.py status
> python pf.py fetch 10.1038/nature14539
> ```

---

## 首次配置

### 1. 设置邮箱

Unpaywall（开放获取检索）要求填真实邮箱，否则会返回 422 而静默失效：

```bash
paper-fetcher config-cmd --email you@example.edu.cn
```

### 2. 登录机构账号

```bash
paper-fetcher login
```

会弹出一个浏览器窗口，按提示完成统一身份认证，然后**在资源门户里点进至少一个数据库**（如 ScienceDirect），确认地址栏已经是数据库网站后，回到命令行按回车。

> **为什么必须进数据库**：统一身份认证只回答「你是谁」；能下载论文的 cookie 是**进入数据库那一刻**出版商才发的。停在门户页就保存，只会拿到身份提供方的 cookie，对下载毫无用处。
>
> `paper-fetcher status` 会显示「出版商 Database」覆盖情况，一眼看出是否成功。

登录有效期约 8 小时，过期重跑一次即可。

---

## 用法

```bash
# 按 DOI 抓取
paper-fetcher fetch 10.1038/nature14539

# arXiv
paper-fetcher fetch 1706.03762
paper-fetcher fetch arxiv:2301.08745

# 只要纯文本（省 token）
paper-fetcher fetch 10.1038/nature14539 -t

# 指定 PDF 输出目录
paper-fetcher fetch 10.1038/nature14539 -o ./papers

# 批量（一行一个 DOI，或 # 开头的注释行）
paper-fetcher batch dois.txt -o ./papers

# 检索
paper-fetcher search "gastrulation zebrafish morphogenesis" --year 2020-2026

# 查看状态 / 诊断
paper-fetcher status
paper-fetcher doctor --clean
```

---

## 接入 MCP

配置示例见 [`mcp-config.example.json`](mcp-config.example.json)，把占位符替换成你的实际路径即可。

```json
{
  "mcpServers": {
    "paper-fetcher": {
      "command": "python",
      "args": ["-X", "utf8", "<路径>/pf.py", "mcp"],
      "env": { "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1" }
    }
  }
}
```

提供的工具：

| 工具 | 作用 |
|---|---|
| `fetch_paper` | 按 DOI / arXiv 编号抓全文 |
| `fetch_many` | 一次抓多篇 |
| `search_papers` | 检索论文 |
| `get_paper_metadata` | 只取元数据 |
| `get_journal_metrics` | 期刊影响因子与引用指标 |
| `session_status` | 检查机构登录状态 |
| `set_email` | 设置 Unpaywall 邮箱 |
| `forget_session` | 清除登录缓存 |

> **MCP 进程不会弹浏览器。** 服务端没有交互通道，所以付费论文必须先手动跑一次 `paper-fetcher login`。

---

## 期刊指标与分区

```bash
paper-fetcher metrics 10.1038/nature14539
paper-fetcher metrics 0028-0836          # 按 ISSN
paper-fetcher metrics "Cell"             # 按刊名
```

输出：

```
**期刊 Journal:** Nature
**ISSN:** 0028-0836
**出版社 Publisher:** Nature Portfolio
**影响因子（2 年平均被引，JIF 口径）:** 21.46
**期刊 h-index:** 1984
**本文被引:** 112525
```

### 数据来源与口径

指标来自 [OpenAlex](https://openalex.org)，开放、无需密钥。其中 `2yr_mean_citedness`
是**近两年发表论文的平均被引次数**——与 Journal Impact Factor 的算术定义相同，
但基于 OpenAlex 的引用图谱而非 Clarivate 的语料，**数值会与官方 JCR IF 有差异**。

官方 JCR 影响因子属 Clarivate 专有数据，需订阅才能获取，本项目不抓取。

### 关于中科院分区（重要）

**本工具不提供中科院分区，因为官方数据源已经不存在了。**

- 2026-03-27：中科院文献情报中心公告，**2026 年起不再更新与发布期刊分区表**，并声明任何其他机构发布的分区表均与文献中心无关
- 2026-09-30：在线平台及**全部 API 接口**停止运行

实测 `fenqubiao.com` 与 `api.fenqubiao.com` 均已无法连接。

因此本工具改为输出 **ISSN**，供你对照所在机构授权的存量分区表。这是目前唯一
可靠且合规的做法。

> 若你的学校仍有内部分区系统（多所高校转为「存量数据应急使用」），可用 ISSN
> 去那里查询。

---

## 换一所学校怎么改

接入层的机构相关部分集中在 `paper_fetcher/imu.py`：

| 配置项 | 说明 |
|---|---|
| `IMU_IDP_ENTITY_ID` | 学校统一身份认证的 SAML 实体 ID |
| `IMU_CARSI_ENTRY` | CARSI WAYF-less 登录入口 |
| `CARSI_DATABASES` | 常用数据库清单 |
| `PUBLISHER_COOKIE_MARKERS` | 判定「拿到出版商 cookie」的域名特征 |

CARSI 联盟内的学校通常只需改 `IMU_IDP_ENTITY_ID` 与入口即可。若学校用 EZproxy 或纯 VPN，则需要另写接入层。

---

## 关于代理

Clash、v2ray 这类本地代理常把学术站点的 TLS 连接重置，表现为：

```
SSLError: UNEXPECTED_EOF_WHILE_READING
```

工具会**自动检测并绕过代理重试**，日志中可见：

```
TLS failure for api.unpaywall.org (proxied=True)
Retrying api.unpaywall.org directly without the system proxy...
```

若某站点持续失败，把它加入代理软件的直连规则。

---

## 配置位置

默认在 `~/.paper-fetcher/`：

```
config.json     配置（含邮箱）
cookies.json    机构登录 cookie —— 敏感，勿外传
papers/         下载的 PDF
cache/          抓取结果缓存
browser-profile/  自动化浏览器配置目录
```

若家目录不可写，用环境变量换位置：

```bash
set PF_HOME=D:\paperfetcher        # Windows
export PF_HOME=/data/paperfetcher  # macOS / Linux
```

---

## ⚠️ 使用须知

1. **本工具用你个人的机构账号访问学校已购资源。** 账号仅供本人使用，请勿共享。
2. **多数高校（包括内蒙古大学）明确禁止批量恶意下载、爬虫抓取文献**，并说明一旦触发数据库风控，会**封禁个人 CARSI 访问权限**。请把 `batch` 用于小批量自读（十来篇），**不要用來跑几百上千个 DOI**。
3. 出版社的订阅协议通常也限制自动化抓取。个人研读一般无人追究，但大规模抓取有实际风险，**后果由使用者承担**。
4. `cookies.json` 等同于你的登录凭证，**绝不要提交到版本库或分享给他人**。本项目的 `.gitignore` 已默认排除。
5. 本项目仅供学习研究，不对使用行为的合规性作任何担保。

---

## 相对原版的改动

原版有几个会导致装完就跑不起来的问题，本项目一并修复：

| 问题 | 说明 |
|---|---|
| MCP 入口崩溃 | `mcp[cli]>=1.0.0` 现解析到 mcp 2.x，`mcp.server.fastmcp` 已移除。现锁定 `mcp>=1.9,<2`，代码同时兼容两代 API |
| `pymupdf` 下限错误 | 模块名 `pymupdf` 自 1.24.3 才有，原声明 `>=1.23.0` 会 ImportError |
| 邮箱缺失静默失效 | 现缺失或占位时明确报错并给出修复命令 |
| 元数据兜底未实现 | README 声称有 Semantic Scholar 兜底，抓取路径里实际没有，现已实现 |
| `arxiv:` 标识符解析失败 | 重写 arXiv ID 识别 |
| 会话校验误判 | 原「HTTP 200 即有效」会把登录页判成功；现为三态判定，不确定时如实报告 |
| 机构域名硬编码 | 整个 EZproxy 层替换为 CARSI |
| arXiv API 明文 http | 改 https，并增加 abs 页面降级 |
| 零测试 | 65 个单元测试 + MCP 端到端测试 |
| Windows 控制台编码 | 统一 UTF-8，避免中文/emoji 触发 GBK 编码错误 |

新增模块：

- `edge_cdp.py` —— CDP 驱动浏览器，替代 selenium
- `imu.py` —— CARSI 适配（IdP 实体、登录入口、登录页识别）
- `net.py` —— 自动检测并绕过坏代理

---

## 开发

```bash
python tests/test_units.py             # 配置、解析、登录页识别
python tests/test_edge_tab.py          # CDP 标签页（锁死 405 回归）
python tests/test_browser_lifecycle.py # 残留进程与配置目录锁
python tests/test_session_validation.py# 会话判定与出版商 cookie
python tests/test_pdf_metadata.py      # PDF 标题恢复
python tests/test_metrics.py           # 期刊指标口径与诚实标注
python test_mcp_e2e.py                 # MCP 协议端到端
```

---

## License

MIT，见 [LICENSE](LICENSE)。
