# 02 节点参数面板定稿

Type: grilling
Status: resolved

## Question

暴露哪些参数?model 是自由文本还是动态拉取列表?批量图片(IMAGE 为 [B,H,W,C])发第一张还是全发?出错时炸掉工作流还是输出错误文本?

## Answer

- **model = 自由文本** STRING。动态下拉需要在图加载时发网络请求,端点不可达时节点直接坏掉,违背"最简单、最稳"的定位;留作雾区增强。
- 暴露:`provider`(ollama/openai 下拉)、`base_url`、`api_key`、`model`、`preset`、`custom_prompt`(multiline)、`temperature`(0–2,默认 0.7)、`max_tokens`(默认 1024)、`seed`(control_after_generate,方便重抽)、`timeout`(秒,默认 120)。可选输入:`image`(IMAGE)。
- **批量图片全发**:遍历 batch 维逐帧编码为 PNG base64,一次请求全部携带(典型 B=1)。
- **出错抛异常**(RuntimeError/ValueError,带 HTTP 状态码与响应片段):失败必须炸掉工作流。返回错误文本会静默污染下游提示词,不可接受。

## Comments

2026-08-07:用户以"其他都可"采纳推荐,快速通道落定。
