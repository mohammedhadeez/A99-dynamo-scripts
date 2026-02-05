## 2025-02-14 - Optimized IfcOpenShell Iteration
**Learning:** Iterating `element.__dict__` and skipping 'id'/'type' with `if` checks is ~27% faster than using `try-except AttributeError` for `ifcopenshell` elements. Python 3.12 exception handling is fast, but avoiding 100+ exceptions per loop is still significantly faster.
**Action:** Always prefer explicit key filtering over exception handling for attribute access when the failing keys are known and frequent.
