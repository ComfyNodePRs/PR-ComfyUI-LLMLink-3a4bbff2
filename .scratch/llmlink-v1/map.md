# Map: ComfyUI-LLMLink v1

Label: wayfinder:map

## Destination

ComfyUI-LLMLink 插件在本仓库内实现完成并通过端到端验证:单一 `LLM Chat` 节点、双协议(Ollama 原生 / OpenAI 兼容)、多模态(图片可选)、纯 Python 标准库 HTTP(零新增依赖)、输出纯文本,README 齐全。

## Notes

- Tracker:本地 markdown(`.scratch/`,见 `issue-tracker-local.md` 约定)。
- **执行覆盖**:用户选定终点为"插件写完并可用",执行纳入地图,不止于规划。
- 2026-08-07:用户指示快速通道("开始实现","其他都可" = 采纳建图 session 中给出的推荐答案,预设默认自然语言风格),故 01–05 在同一 session 内落定;06 为 HITL 验证票留给用户。
- 依赖红线:除 ComfyUI 核心自带(numpy / Pillow / torch)与 Python 标准库外,不 import 任何第三方包;无 requirements.txt。
- 相关技能:/grilling、/domain-modeling、/prototype。

## Decisions so far

- [01 凭据与连接配置的存放方式](issues/01-credentials.md) — api_key 为节点 widget,留空时回退环境变量 `LLMLINK_API_KEY` → `OPENAI_API_KEY`;base_url 默认 Ollama 本地地址;README 警示 workflow JSON 泄漏。
- [02 节点参数面板定稿](issues/02-param-panel.md) — model 自由文本、可留空(自动查询端点选第一个模型,2026-08-07 修订);暴露 temperature / max_tokens / seed(control_after_generate)/ timeout;批量图片全部发送;出错抛异常炸掉工作流。
- [03 默认反推提示词设计](issues/03-prompt-presets.md) — 预设三档 `natural`(默认)/ `tags` / `none`;custom_prompt 非空时整体覆盖预设。
- [04 双协议多模态请求格式](issues/04-protocol-research.md) — Ollama 原生 `/api/chat` 用 `messages[].images`(裸 base64);OpenAI 用 content 数组 + `image_url` data URL;tensor [B,H,W,C] float01 → PNG → base64。
- [05 实现插件](issues/05-implement.md) — 已实现:`llmlink.py`(节点 + 双适配器)、`__init__.py`、`pyproject.toml`、README。

## Not yet specified

- 流式输出 / 生成进度显示(取决于实测体验)。
- 动态拉取模型列表(`/api/tags`、`/v1/models`)的刷新交互。
- 发布到 ComfyUI Manager / Registry(pyproject.toml 已预留元数据)。

## Out of scope

- 多轮对话 / 会话历史 — 用户明确排除(2026-08-07)。
- Anthropic / Gemini 等原生 SDK 协议 — 与"纯 HTTP 双格式"定位冲突。
- 工具调用 / Agent 能力 — 超出"文本与反推提示词"定位。
