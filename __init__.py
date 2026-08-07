from .llmlink import LLMLinkChat

NODE_CLASS_MAPPINGS = {
    "LLMLinkChat": LLMLinkChat,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "LLMLinkChat": "LLM Chat (LLMLink)",
}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
