# 05 实现插件

Type: task
Status: resolved
Blocked by: 01, 02, 03, 04

## Question

按 01–04 的决策实现插件:`llmlink.py`(单节点 + 双适配器 + 预设)、`__init__.py`(节点注册)、`pyproject.toml`(Registry 元数据,零依赖)、README(安装、参数、安全警示)。

## Answer

已实现,零第三方 import(标准库 + ComfyUI 自带 numpy/Pillow):

- `llmlink.py` — `LLMLinkChat` 节点:`PRESETS`(natural/tags/none)、`_images_to_b64_pngs`(逐帧 [B,H,W,C]→PNG→base64)、`_post_json`(urllib,HTTP/网络/非 JSON 三类错误各带上下文抛 RuntimeError)、`_chat_ollama`(`/api/chat`,`options.{temperature,num_predict,seed}`)、`_chat_openai`(自动拼 `/chat/completions`,带图用 content 数组,纯文本用字符串,Bearer 头可选)。
- `__init__.py` — `NODE_CLASS_MAPPINGS` / 显示名 `LLM Chat (LLMLink)`。
- `pyproject.toml` — `dependencies = []`,Registry 元数据预留。
- `README.md` — 安装、参数表、api_key 泄漏警示与环境变量回退、三个典型用法。

本机无 Python LSP、执行红线禁止运行,静态与运行时验证归 06。

## Comments

2026-08-07:与建图同 session 完成(用户快速通道指示)。
