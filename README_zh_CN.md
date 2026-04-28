# SJTU MCP

[English](./README.md) | 中文

![Claude Code](https://img.shields.io/badge/Claude%20Code-Supported-D97757)
![Codex](https://img.shields.io/badge/Codex-Supported-111827)
![SJTU API](https://img.shields.io/badge/SJTU%20API-OpenAI%20Compatible-2563EB)
![Version](https://img.shields.io/badge/Version-0.1.1-F59E0B)
![License](https://img.shields.io/badge/License-MIT-16A34A)

把你的上海交大致远一号 API key，真正接进 `Claude Code` 和 `Codex`。

`SJTU MCP` 把 SJTU 托管的大模型 API 封装成一个本地 MCP Server，让你不需要反复手写脚本，就能直接在日常 agent 工作流里调用这些模型。

## 项目初衷

你是不是已经申请了上海交大致远一号的 API key，但还是觉得它很难真正用起来？

这个项目就是为了解决这个问题：

- 你已经拿到了 API 访问权限
- 你希望直接在 `Claude Code` 或 `Codex` 里用它
- 但 SJTU 提供的接口本身并不能直接无缝接进这些 agent 工具
- 你不想每次都自己重新写一遍接入脚本

## 亮点

- 支持 `Claude Code`
- 支持 `Codex`
- 支持文本和视觉任务
- 使用 SJTU 的 OpenAI 兼容接口
- 可以自然接入现有 MCP 工作流

## 目录

- [快速开始](#快速开始)
- [环境变量](#环境变量)
- [Claude Code](#claude-code)
- [Codex](#codex)
- [工具](#工具)
- [示例](#示例)
- [推荐模型用法](#推荐模型用法)
- [说明](#说明)

## 快速开始

对大多数使用者来说，最简单的路径是：

1. `git clone` 这个仓库
2. `cd` 进入项目目录
3. 安装一次
4. 把它作为全局 MCP 配到 `Claude Code` 或 `Codex`

```bash
git clone https://github.com/EternalWavee/sjtu-mcp.git
cd sjtu-mcp
pip install -e .
```

安装完成后，客户端会在需要时自动启动这个 server。正常使用时，不需要你每次手动运行服务命令。

## 环境变量

必填：

- `SJTU_API_KEY`

可选：

- `SJTU_API_BASE_URL`
- `SJTU_DEFAULT_TEXT_MODEL`
- `SJTU_DEFAULT_REASONING_MODEL`
- `SJTU_DEFAULT_VISION_MODEL`
- `SJTU_REQUEST_TIMEOUT`

使用方式：

- [`.env.example`](./.env.example) 只是变量清单模板
- 实际使用时，请把这些变量填到 MCP 配置里的 `env` 字段中

## Claude Code

### 推荐：User Scope

如果你希望 `sjtu` 在这台机器上的所有 `Claude Code` 项目里都可用，优先用这个。

```powershell
claude mcp add sjtu --scope user -- python -m sjtu_mcp.server
```

然后：

1. 打开 `~/.claude.json`
2. 找到 `sjtu` 这个条目
3. 把 [examples/claude-project.mcp.json](./examples/claude-project.mcp.json) 里的 `env` 内容补进去
4. 把 `your-api-key` 改成你自己的 key

检查：

```powershell
claude mcp list
```

### Project Scope

如果你想把共享配置一起放进仓库，方便同学复用，可以用这个。

使用方式：

1. 把 [examples/claude-project.mcp.json](./examples/claude-project.mcp.json) 复制到项目根目录并命名为 `.mcp.json`
2. 把 `your-api-key` 改成你自己的 key
3. 按需要调整默认模型和超时

Windows / macOS 示例：

```json
{
  "mcpServers": {
    "sjtu": {
      "command": "python",
      "args": ["-m", "sjtu_mcp.server"],
      "env": {
        "SJTU_API_BASE_URL": "https://models.sjtu.edu.cn/api/v1",
        "SJTU_API_KEY": "your-api-key",
        "SJTU_DEFAULT_TEXT_MODEL": "deepseek-chat",
        "SJTU_DEFAULT_REASONING_MODEL": "deepseek-reasoner",
        "SJTU_DEFAULT_VISION_MODEL": "qwen3vl",
        "SJTU_REQUEST_TIMEOUT": "180"
      }
    }
  }
}
```

### Local Scope

如果你只想在当前项目自己使用，而且不想把配置提交到 git，可以用这个。

```powershell
claude mcp add sjtu --scope local -- python -m sjtu_mcp.server
```

然后同样把 `env` 补到对应的 MCP 配置里。

## Codex

### 推荐：全局配置

如果你希望 `sjtu` 在这台机器上的所有 `Codex` 项目里都可用，优先用这个。

```powershell
codex mcp add sjtu -- python -m sjtu_mcp.server
```

然后：

1. 打开你自己的 `~/.codex/config.toml`
2. 把 [examples/codex-config.toml](./examples/codex-config.toml) 的内容复制进去
3. 把 `your-api-key` 改成你自己的 key
4. 保存后重新打开 Codex 或重新加载 MCP

检查：

```powershell
codex mcp list
```

### 配置文件方式

如果你本来就是手动维护 `~/.codex/config.toml`，可以直接使用下面这个模板：

```toml
[mcp_servers.sjtu]
command = "python"
args = ["-m", "sjtu_mcp.server"]

[mcp_servers.sjtu.env]
SJTU_API_BASE_URL = "https://models.sjtu.edu.cn/api/v1"
SJTU_API_KEY = "your-api-key"
SJTU_DEFAULT_TEXT_MODEL = "deepseek-chat"
SJTU_DEFAULT_REASONING_MODEL = "deepseek-reasoner"
SJTU_DEFAULT_VISION_MODEL = "qwen3vl"
SJTU_REQUEST_TIMEOUT = "180"
```

## 工具

- `sjtu_models`
- `sjtu_text`
- `sjtu_vision`
- `sjtu_cheap_task`

## 示例

### 输入

```text
请调用 sjtu_vision 分析图片里面的内容 ./assets/test.png
```

![test](./assets/test.png)

### 输出

![answer](./assets/answer.png)

## 推荐模型用法

- `deepseek-chat`
  - 适合作为总结、改写、清洗、低风险文本任务的默认模型
- `minimax` 或 `glm-5`
  - 适合轻量改写、分类、结构化抽取
- `deepseek-reasoner`
  - 更适合真正需要多步推理的任务
- `qwen3vl`
  - 适合作为截图理解、OCR 风格抽取、图片理解的首选
- `qwen3coder`
  - 适合代码相关辅助任务

## 说明

- 当前实现默认使用 OpenAI 兼容接口：`/models` 和 `/chat/completions`
- 本地图片会被编码成 data URL 后发送
- 如果 SJTU endpoint 在某些模型上有特殊兼容性问题，可以继续扩展 [src/sjtu_mcp/server.py](./src/sjtu_mcp/server.py)
