# 01 凭据与连接配置的存放方式

Type: grilling
Status: resolved

## Question

api_key 直接放节点 widget 会随 workflow JSON 分享而泄漏。api_key 与 base_url 放 widget、配置文件还是环境变量?base_url 默认值怎么给?

## Answer

- `api_key` 是节点上的 STRING widget(默认空)。**留空时**按顺序回退环境变量:`LLMLINK_API_KEY` → (仅 openai)`OPENAI_API_KEY`。Ollama 不需要 key。
- 推荐分享 workflow 的用户把 widget 留空、用环境变量;README 中明确警示"widget 里的 key 会被写进 workflow JSON"。
- `base_url` 是 STRING widget,默认 `http://127.0.0.1:11434`(provider 默认 ollama);OpenAI 场景填 `https://api.openai.com/v1` 或任意兼容端点。
- 不引入配置文件 — 避免额外状态与文档负担。

## Comments

2026-08-07:用户以"其他都可"采纳推荐,快速通道落定。
