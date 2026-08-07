# 02 节点参数面板定稿

Type: grilling
Status: resolved

## Question

暴露哪些参数?model 是自由文本还是动态拉取列表?批量图片(IMAGE 为 [B,H,W,C])发第一张还是全发?出错时炸掉工作流还是输出错误文本?

## Answer

- **model = 自由文本** STRING,**可留空**(2026-08-07 修订):留空时在执行期自动查询端点(Ollama `GET /api/tags`、OpenAI `GET /models`)并选用第一个模型;列表为空则带指引报错。动态下拉仍不做 — 它要求图加载时端点可达;执行期查询只在真正运行时发生,失败路径与聊天请求一致。
- 暴露:`provider`(ollama/openai 下拉)、`base_url`、`api_key`、`model`、`preset`、`custom_prompt`(multiline)、`temperature`(0–2,默认 0.7)、`max_tokens`(默认 1024)、`seed`(control_after_generate,方便重抽)、`timeout`(秒,默认 120)。可选输入:`image`(IMAGE)。
- **批量图片全发**:遍历 batch 维逐帧编码为 PNG base64,一次请求全部携带(典型 B=1)。
- **出错抛异常**(RuntimeError/ValueError,带 HTTP 状态码与响应片段):失败必须炸掉工作流。返回错误文本会静默污染下游提示词,不可接受。

## Comments

2026-08-07:用户以"其他都可"采纳推荐,快速通道落定。

2026-08-07(E2E 反馈):用户要求"除 url 外全部可留空"。model 改为可选 + 自动探测;api_key / custom_prompt / image 本就可空。已实施于 `llmlink.py`(`_auto_model_ollama` / `_auto_model_openai`)。
