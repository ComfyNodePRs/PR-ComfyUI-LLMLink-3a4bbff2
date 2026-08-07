"""ComfyUI-LLMLink — SDK-free multimodal LLM node.

Talks to Ollama (native /api/chat) and any OpenAI-compatible endpoint
(/chat/completions) over plain HTTP via the Python standard library.
No third-party imports beyond what ComfyUI core already ships
(numpy / Pillow / torch).
"""

import base64
import io
import json
import os
import urllib.error
import urllib.request

PRESETS = {
    "natural": (
        "Describe this image as a single, detailed text-to-image prompt in "
        "natural language. Cover the main subject, appearance, clothing, pose, "
        "environment, lighting, mood, composition, camera angle and artistic "
        "style. Write one flowing paragraph. Output only the prompt itself — "
        "no preamble, no quotes, no explanations."
    ),
    "tags": (
        "Describe this image as a comma-separated list of booru-style tags "
        "for a text-to-image model. Start with the most important subject "
        "tags, then appearance, clothing, pose, environment, lighting, "
        "composition and style tags. Use lowercase tags separated by commas. "
        "Output only the tag list — no preamble, no explanations."
    ),
    "none": "",
}

_DEFAULT_TIMEOUT = 120


def _images_to_b64_pngs(image):
    """Convert a ComfyUI IMAGE tensor [B,H,W,C] float 0-1 to base64 PNGs."""
    import numpy as np
    from PIL import Image

    arr = image.detach().cpu().numpy() if hasattr(image, "detach") else np.asarray(image)
    if arr.ndim == 3:
        arr = arr[None]
    encoded = []
    for frame in arr:
        frame = np.clip(frame * 255.0, 0, 255).astype(np.uint8)
        buf = io.BytesIO()
        Image.fromarray(frame).save(buf, format="PNG")
        encoded.append(base64.b64encode(buf.getvalue()).decode("ascii"))
    return encoded


def _http_json(url, payload, headers, timeout):
    """POST `payload` as JSON, or GET when `payload` is None; return parsed JSON."""
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="GET" if data is None else "POST")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    for key, value in headers.items():
        req.add_header(key, value)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read()
    except urllib.error.HTTPError as err:
        try:
            detail = err.read().decode("utf-8", "replace")[:500]
        except Exception:
            detail = ""
        raise RuntimeError(f"LLMLink: HTTP {err.code} from {url}: {detail}") from None
    except urllib.error.URLError as err:
        raise RuntimeError(f"LLMLink: cannot reach {url}: {err.reason}") from None
    try:
        return json.loads(body)
    except ValueError:
        snippet = body[:200].decode("utf-8", "replace")
        raise RuntimeError(f"LLMLink: non-JSON response from {url}: {snippet}") from None


def _auto_model_ollama(base_url, timeout):
    data = _http_json(base_url.rstrip("/") + "/api/tags", None, {}, timeout)
    models = data.get("models") or []
    if not models:
        raise RuntimeError(
            "LLMLink: model is empty and Ollama has no models installed — "
            "`ollama pull` one or fill in model."
        )
    return models[0]["name"]


def _auto_model_openai(base_url, api_key, timeout):
    url = base_url.rstrip("/")
    if url.endswith("/chat/completions"):
        url = url[: -len("/chat/completions")]
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    data = _http_json(url + "/models", None, headers, timeout)
    items = data.get("data") or []
    if not items:
        raise RuntimeError(
            "LLMLink: model is empty and the endpoint's /models list is empty — "
            "fill in model."
        )
    return items[0]["id"]


def _chat_ollama(base_url, model, prompt, images, temperature, max_tokens, seed, timeout):
    message = {"role": "user", "content": prompt}
    if images:
        message["images"] = images
    payload = {
        "model": model,
        "messages": [message],
        "stream": False,
        "options": {
            "temperature": temperature,
            "num_predict": max_tokens,
            "seed": seed,
        },
    }
    url = base_url.rstrip("/") + "/api/chat"
    data = _http_json(url, payload, {}, timeout)
    try:
        return data["message"]["content"]
    except (KeyError, TypeError):
        raise RuntimeError(
            f"LLMLink: unexpected Ollama response: {json.dumps(data)[:300]}"
        ) from None


def _chat_openai(base_url, api_key, model, prompt, images, temperature, max_tokens, seed, timeout):
    if images:
        content = []
        if prompt:
            content.append({"type": "text", "text": prompt})
        for b64 in images:
            content.append(
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/png;base64,{b64}"},
                }
            )
    else:
        content = prompt
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": content}],
        "temperature": temperature,
        "max_tokens": max_tokens,
        "seed": seed,
        "stream": False,
    }
    headers = {}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    url = base_url.rstrip("/")
    if not url.endswith("/chat/completions"):
        url += "/chat/completions"
    data = _http_json(url, payload, headers, timeout)
    try:
        text = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise RuntimeError(
            f"LLMLink: unexpected OpenAI-format response: {json.dumps(data)[:300]}"
        ) from None
    return text or ""


class LLMLinkChat:
    CATEGORY = "LLMLink"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("text",)
    FUNCTION = "chat"
    DESCRIPTION = (
        "Chat with an LLM/VLM over plain HTTP (Ollama native or any "
        "OpenAI-compatible endpoint). Optional image input for prompt "
        "reverse-engineering; outputs plain text."
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "provider": (["ollama", "openai"], {"default": "ollama"}),
                "base_url": ("STRING", {"default": "http://127.0.0.1:11434"}),
                "api_key": ("STRING", {"default": ""}),
                "model": ("STRING", {"default": "", "tooltip": "留空 = 自动选用端点上的第一个可用模型 / empty = auto-pick the first model the endpoint lists"}),
                "preset": (list(PRESETS.keys()), {"default": "natural"}),
                "custom_prompt": ("STRING", {"multiline": True, "default": ""}),
                "temperature": (
                    "FLOAT",
                    {"default": 0.7, "min": 0.0, "max": 2.0, "step": 0.05},
                ),
                "max_tokens": ("INT", {"default": 1024, "min": 1, "max": 65536}),
                "seed": (
                    "INT",
                    {"default": 0, "min": 0, "max": 0x7FFFFFFF, "control_after_generate": True},
                ),
                "timeout": ("INT", {"default": _DEFAULT_TIMEOUT, "min": 1, "max": 3600}),
            },
            "optional": {
                "image": ("IMAGE",),
            },
        }

    def chat(
        self,
        provider,
        base_url,
        api_key,
        model,
        preset,
        custom_prompt,
        temperature,
        max_tokens,
        seed,
        timeout,
        image=None,
    ):
        prompt = custom_prompt.strip() or PRESETS[preset]
        images = _images_to_b64_pngs(image) if image is not None else []
        if not prompt and not images:
            raise ValueError(
                "LLMLink: empty prompt and no image — nothing to send. "
                "Pick a preset, write a custom_prompt, or connect an image."
            )
        base_url = base_url.strip()
        if not base_url:
            raise ValueError("LLMLink: base_url is empty.")

        key = api_key.strip() or os.environ.get("LLMLINK_API_KEY", "")
        if not key and provider == "openai":
            key = os.environ.get("OPENAI_API_KEY", "")

        model = model.strip()
        if not model:
            if provider == "ollama":
                model = _auto_model_ollama(base_url, timeout)
            else:
                model = _auto_model_openai(base_url, key, timeout)

        if provider == "ollama":
            text = _chat_ollama(
                base_url, model, prompt, images, temperature, max_tokens, seed, timeout
            )
        else:
            text = _chat_openai(
                base_url, key, model, prompt, images, temperature, max_tokens, seed, timeout
            )
        return (text.strip(),)
