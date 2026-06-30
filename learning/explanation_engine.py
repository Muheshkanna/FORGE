ERROR_DATABASE = {
    "SyntaxError": {
        "what": "Python doesn't understand your code's grammar.",
        "why": "You likely missed a symbol like a colon (:), parenthesis (), or quotes (\"\").",
        "fix": "Check the end of the line or the line above it for missing symbols.",
        "example": "BAD: if x == 5\nGOOD: if x == 5:",
        "pro_fix": "Fix missing punctuation (colon, parenthesis, quote)."
    },
    "NameError": {
        "what": "You tried to use a variable or function that hasn't been defined.",
        "why": "Python cannot find the name in memory. This usually means a typo, or you forgot to assign it a value first.",
        "fix": "Check your spelling, or make sure you define the variable before using it.",
        "example": "BAD: print(usre_name)\nGOOD: print(user_name)",
        "pro_fix": "Define the variable before use, or check for typos."
    },
    "ZeroDivisionError": {
        "what": "You tried to divide a number by zero.",
        "why": "In mathematics, dividing by zero is undefined, and Python prevents you from doing it.",
        "fix": "Ensure the denominator (the number you are dividing by) is never 0. You can use an if-statement to check this.",
        "example": "BAD: result = 10 / 0\nGOOD: result = 10 / 2",
        "pro_fix": "Add a check to prevent division by zero."
    },
    "TypeError": {
        "what": "You tried to perform an operation on the wrong type of data.",
        "why": "Python doesn't know how to combine certain types, like adding a word (string) and a number (int).",
        "fix": "Convert one of the values so they match. Use str() for text or int() for numbers.",
        "example": "BAD: 'Age: ' + 25\nGOOD: 'Age: ' + str(25)",
        "pro_fix": "Cast variables to compatible types (e.g., str() or int())."
    },
    "IndentationError": {
        "what": "Your code is not indented correctly.",
        "why": "Python uses spaces at the start of a line to know which blocks of code belong together (like inside an if-statement).",
        "fix": "Make sure you use exactly 4 spaces to indent, and that lines in the same block line up perfectly.",
        "example": "BAD:\nif True:\nprint('hi')\n\nGOOD:\nif True:\n    print('hi')",
        "pro_fix": "Fix indentation (use 4 spaces consistently)."
    }
}

def get_learn_explanation(error_type: str, message: str) -> str:
    data = ERROR_DATABASE.get(error_type)
    if not data:
        return f"\n[LEARN MODE] Let's break this down:\n\n• What went wrong: {error_type}\n• Details: {message}\n• How to fix it: Look up this specific error to see what causes it.\n"
        
    return (
        f"\n[LEARN MODE] Let's break this down:\n\n"
        f"• What went wrong: {data['what']}\n"
        f"• Why it happened: {data['why']}\n"
        f"• How to fix it: {data['fix']}\n\n"
        f"• Example:\n{data['example']}\n"
    )

def get_pro_explanation(error_type: str, message: str) -> str:
    data = ERROR_DATABASE.get(error_type)
    pro_fix = data['pro_fix'] if data else "Check trace for details."
    
    return f"\n[PRO MODE] {error_type}: {pro_fix}\n(Details: {message})\n"
