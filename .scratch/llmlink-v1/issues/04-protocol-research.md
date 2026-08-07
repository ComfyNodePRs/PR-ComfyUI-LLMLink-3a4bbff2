# 04 双协议多模态请求格式调研

Type: research
Status: resolved

## Question

Ollama 原生 `/api/chat` 的 `images` 字段与 OpenAI `image_url` data URL 的确切格式?ComfyUI IMAGE tensor → base64 的转换细节?

## Answer

- **Ollama 原生** `POST {base}/api/chat`,body:`{"model", "messages": [{"role": "user", "content": "<prompt>", "images": ["<裸base64>", ...]}], "stream": false, "options": {"temperature", "num_predict", "seed"}}`。`images` 是**裸 base64 串**(无 data URL 前缀)。非流式响应取 `data["message"]["content"]`。
- **OpenAI 兼容** `POST {base}/chat/completions`(base_url 末尾自动拼接,已含则不重复),header `Authorization: Bearer <key>`。带图时 `content` 为数组:`[{"type": "text", "text": ...}, {"type": "image_url", "image_url": {"url": "data:image/png;base64,..."}}]`;纯文本时 `content` 直接用字符串(兼容性最好)。用 `max_tokens`(兼容服务器接受度最高)。响应取 `choices[0].message.content`。
- **tensor 转换**:ComfyUI IMAGE 为 float32 `[B,H,W,C]`、值域 0–1。逐帧 `clip(x*255, 0, 255).astype(uint8)` → `PIL.Image.fromarray` → PNG bytes → `base64.b64encode`。PNG 无损、双端通吃。
- urllib 默认尊重 `HTTP(S)_PROXY` 环境变量,无需额外处理。

## Comments

2026-08-07:格式为稳定公开 API,charting session 内直接落定。
