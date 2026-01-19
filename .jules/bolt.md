## 2024-05-23 - [IfcOpenShell Optimization]
**Learning:** `element.get_info()` is roughly 6x faster than iterating `element.__dict__` for extracting IFC attributes. It also correctly retrieves properties like `id` (as integer) and `type` which are not directly available or are methods in `__dict__`.
**Action:** When extracting bulk data from IFC elements, always prefer `element.get_info()`. Avoid iterating `__dict__` as it's slower and less complete.
