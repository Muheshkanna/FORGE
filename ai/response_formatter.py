import re

def format_response(raw_text: str) -> str:
    """
    Cleans up Gemini's raw markdown response for display in the
    plain-text chat panel.

    - Converts ```python ... ``` blocks to clearly indented sections
    - Removes excess blank lines
    - Preserves bullet points and numbered lists
    """
    if not raw_text:
        return ""

    # Replace ```python ... ``` with a clean header + indented code
    def replace_code_block(match):
        lang  = match.group(1).strip()
        code  = match.group(2).strip()
        label = f"[{lang.upper()} CODE]" if lang else "[CODE]"
        indented = "\n".join("    " + line for line in code.splitlines())
        return f"\n{label}\n{indented}\n"

    text = re.sub(r"```(\w*)\n(.*?)```", replace_code_block, raw_text, flags=re.DOTALL)

    # Remove bold/italic markdown markers (* and **)
    text = re.sub(r"\*{1,2}(.+?)\*{1,2}", r"\1", text)

    # Collapse more than 2 consecutive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()
