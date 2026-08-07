# 06 端到端验证 + 修正

Type: task (HITL)
Status: open
Blocked by: 05

## Question

代码红线禁止 agent 在本机运行 ComfyUI / 安装任何东西,验证由用户执行,agent 按结果修正。清单:

1. **装载**:把仓库放进 `ComfyUI/custom_nodes/` 并重启,确认启动日志无 import 报错,节点 `LLM Chat (LLMLink)` 出现在 `LLMLink` 分类下。
2. **Ollama 文本**:`provider=ollama`,默认 base_url,`preset=none` + `custom_prompt`(如 "用一句话介绍你自己"),接 Show Text / Preview Any,确认输出纯文本。
3. **Ollama 反推**:Load Image → `image`,`preset=natural`,vision 模型(如 `qwen2.5vl:7b`),确认输出为一段自然语言提示词、无前言引号;换 `preset=tags` 确认标签风格。
4. **OpenAI 兼容**:`provider=openai`,`base_url=https://api.openai.com/v1`(或任意兼容端点),widget 填 key 或留空走 `OPENAI_API_KEY`,重复 2 和 3。
5. **错误路径**:base_url 指向不存在的端口 → 节点应报 "cannot reach" 并中断工作流;model 填错 → 应带 HTTP 状态码报错。
6. **重抽**:改 `seed` 后节点重新执行(缓存失效)。

## Answer

(待用户回填验证结果;发现问题开新 ticket 或直接在此评论。)
