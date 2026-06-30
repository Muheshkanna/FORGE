_SYSTEM_BASE = (
    "You are Forge AI, an educational Python coding assistant built into the Forge IDE. "
    "You are helping a learner write, debug, and improve Python code. "
    "Keep responses concise and relevant. "
    "When showing code, use plain code blocks. "
    "Never add disclaimers about being an AI."
)

def _mode_instruction(is_learn_mode: bool) -> str:
    if is_learn_mode:
        return (
            "The user is in Learn Mode. Explain concepts clearly, step by step, "
            "as if teaching a beginner. Include examples when helpful."
        )
    return (
        "The user is in Professional Mode. Be concise and direct. "
        "Skip basic explanations — give quick, precise answers."
    )

def _code_block(code: str, label: str = "Code") -> str:
    if not code or not code.strip():
        return f"[No {label} provided]"
    return f"```python\n{code.strip()}\n```"

def build_explain_prompt(context) -> str:
    return (
        f"{_SYSTEM_BASE}\n{_mode_instruction(context.is_learn_mode)}\n\n"
        f"The user wants an explanation of the following Python code:\n"
        f"{_code_block(context.selected_code, 'code')}\n\n"
        f"Explain what it does, how it works, and any important concepts involved."
    )

def build_debug_prompt(context) -> str:
    error_section = (
        f"The following error occurred:\n```\n{context.last_error.strip()}\n```\n\n"
        if context.last_error else
        "[No error recorded — the user clicked Debug without a recent error.]\n\n"
    )
    return (
        f"{_SYSTEM_BASE}\n{_mode_instruction(context.is_learn_mode)}\n\n"
        f"The user needs help debugging their Python code.\n\n"
        f"{error_section}"
        f"Their code:\n{_code_block(context.selected_code, 'code')}\n\n"
        f"Identify the root cause and provide a clear fix."
    )

def build_improve_prompt(context) -> str:
    return (
        f"{_SYSTEM_BASE}\n{_mode_instruction(context.is_learn_mode)}\n\n"
        f"Review this Python code and suggest improvements:\n"
        f"{_code_block(context.selected_code, 'code')}\n\n"
        f"Focus on: readability, correctness, Pythonic style, and edge cases."
    )

def build_snippet_prompt(user_request: str, context) -> str:
    extra = ""
    if context.selected_code and context.selected_code.strip():
        extra = f"\nFor context, here is related code already in the editor:\n{_code_block(context.selected_code)}\n"
    return (
        f"{_SYSTEM_BASE}\n{_mode_instruction(context.is_learn_mode)}\n\n"
        f"The user asks:\n\"{user_request}\"\n{extra}\n"
        f"Provide a clear, working Python code snippet with a brief explanation."
    )
