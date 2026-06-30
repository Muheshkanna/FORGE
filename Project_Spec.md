FORGE — PROJECT SPEC (LOCKED)

This is the single source of truth for the Forge project.

Do NOT modify architecture without explicit approval.

---

PROJECT GOAL

Forge is an Educational Python IDE.

It helps users:
- Write Python code
- Run Python code
- Learn from errors
- Improve programming skills

---

CORE IDEA

Forge is NOT just an editor.

It is:
Code Editor + Learning System + (later) AI Assistant + ML Recommendations

---

DEVELOPMENT PHASES

Phase 1: Skeleton (CURRENT)
- App launches
- Empty window
- No features

Phase 2: UI Shell
- Layout only (editor + panels)

Phase 3: Code Editor
- Tabs, typing, basic editing

Phase 4: Execution Engine
- Run Python code
- Show output

Phase 5: Error Learning System
- Learn Mode / Professional Mode

Phase 6: Learning System
- Track progress

Phase 7: ML Engine
- Recommendations

Phase 8: AI Assistant
- Online chat assistant

---

ARCHITECTURE (FINAL TARGET)

Forge/

main.py

core/
ui/
execution/
learning/
ml/
ai/
services/
utils/
storage/
tests/
docs/

---

RULES

- No placeholder code
- No TODO comments
- No massive files (>400 lines)
- Keep modules independent
- UI must NOT contain business logic
- Everything must be modular

---

MODES

Learn Mode:
Explain errors clearly

Professional Mode:
Show only error + quick fix

---

AI RULE

AI only works when internet is available.
No browser redirects.
Everything stays inside Forge.