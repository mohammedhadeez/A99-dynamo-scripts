## 2026-01-21 - [IfcOpenShell Attribute Access]
**Learning:** `element.get_info()` is significantly faster (~13% on small files) than iterating `element.__dict__` for attribute access in IfcOpenShell. It includes `id` and `type` keys, matching the internal `__dict__` structure, making it a safe drop-in replacement.
**Action:** Always prefer `get_info()` over manual dictionary iteration for IfcOpenShell elements.
