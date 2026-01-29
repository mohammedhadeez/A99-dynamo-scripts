## 2025-01-29 - [IfcOpenShell Attribute Extraction]
**Learning:** In ifcopenshell v0.8.4, `element.__dict__` contains keys like 'type' that raise `AttributeError` when accessed via `getattr(element, key)`. Iterating keys blindly causes expensive exception handling.
**Action:** Always filter out 'type' (and potentially 'id') when iterating `element.__dict__` to extract attributes.
