# 把 paper-fetcher 接入 DeepSeek Harness（MCP）

配置**已实测可用**：用下面这份配置启动，服务器能正常握手并暴露 7 个工具。

---

## 推荐方式：用 dsh-mcp-studio 图形界面加

你装了 **`dsh-mcp-studio`**（MCP 管理器），这是最稳的路子——不用手改配置文件。

1. 在 DSH 里打开 **扩展面板 / 插件面板**
2. 找到 **MCP** 标签页
3. 点 **新增 / Add**
4. 按下面填：

| 字段 | 填什么 |
|---|---|
| **名称 Name** | `paper-fetcher` |
| **传输 Transport** | `stdio` |
| **命令 Command** | `python` |
| **参数 Args** | `-X utf8 <本文件夹路径>\pf.py mcp` |

**环境变量 Env**（三项都要）：

```
PYTHONIOENCODING = utf-8
PYTHONUTF8       = 1
PF_HOME          = <你的家目录>\.paper-fetcher
```

保存后**重启 DSH**（或按它的「重载」）。

> 注意 Args 那一栏：`-X utf8` 和后面两段是**空格分隔**，不是一行。

---

## 备选：用 JSON 导入

如果面板支持导入，直接用本目录的 [`mcp-config.example.json`](mcp-config.example.json)（把里面的占位符改成你自己的路径）：

```json
{
  "mcpServers": {
    "paper-fetcher": {
      "command": "python",
      "args": ["-X", "utf8", "<本文件夹路径>/pf.py", "mcp"],
      "env": {
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1",
        "PF_HOME": "<你的家目录>/.paper-fetcher"
      }
    }
  }
}
```

---

## 关键：先手动登录一次

**MCP 进程不会弹浏览器。** 这是设计使然——服务端没有用户交互通道。

所以顺序必须是：

1. 先双击 `login.bat`，登录内大、进入数据库、按回车
2. 再让 AI 通过 MCP 抓付费论文

没登录也能用：开放获取（Unpaywall）和 arXiv 论文照样能抓。

登录检查：

```
AI 里问："检查 paper-fetcher 的登录状态"
```

会调用 `session_status` 工具，告诉你 cookie 数量和出版商覆盖情况。

---

## 接入后可用的 7 个工具

| 工具 | 作用 | 典型说法 |
|---|---|---|
| `fetch_paper` | 按 DOI/arXiv 抓全文 | "把 10.1038/nature14539 全文拉下来" |
| `fetch_many` | 一次抓多篇 | "这几篇都下载：10.xxx, 10.yyy" |
| `search_papers` | 检索论文 | "搜一下 2024 年后原肠运动的论文" |
| `get_paper_metadata` | 只取元数据 | "这篇的引用数和摘要" |
| `session_status` | 查登录状态 | "登录还有效吗" |
| `set_email` | 设 Unpaywall 邮箱 | "把邮箱设成 xxx@imu.edu.cn" |
| `forget_session` | 清除登录 | "清掉登录缓存" |

---

## 建议现在就做的一步：设邮箱

你现在**还没配邮箱**，所以开放获取检索是关闭的（日志里那句 
`Open-access lookup skipped: No email configured`）。

接入 MCP 后直接说：

> 把 paper-fetcher 的邮箱设成 你的邮箱@imu.edu.cn

或者手动：

```bat
python pf.py config-cmd --email 你的邮箱@imu.edu.cn
```

填了之后，免费论文（PLOS、Nature OA、arXiv 等）才能自动找到并抓下来。

---

## 排错

**面板里显示连不上**
先手动跑一遍确认服务器本身没问题：

```bat
cd <本文件夹路径>
python pf.py mcp
```

正常表现是**卡住不动**（在等 stdin 输入），按 `Ctrl+C` 退出。如果报错，错误信息就是原因。

**常见错误**

| 现象 | 原因 |
|---|---|
| `No such file or directory` | 路径里的中文/空格没处理，或 python 路径不对 |
| `ModuleNotFoundError` | 用了别的 python；确认 `python` 这个 |
| 中文乱码 | 少了 `PYTHONUTF8=1` 或 `PYTHONIOENCODING=utf-8` |
| 能连但抓不到 | 正常——付费论文要先手动 `login.bat` |

**验证 python 路径**

```bat
python --version
```

应该输出 Python 版本。如果换过 Python，把配置里的路径改成 `where python` 的结果。

---

## 我没有自动改你的 DSH 配置，原因

DSH 的配置在 `<你的家目录>\.dsh\`，位于当前工作区**之外**，沙箱不允许写入。所以需要你在图形界面里点几下，或者自己粘贴 JSON。

这样也更安全：MCP 会启动子进程，让用户自己确认加什么是对的。
