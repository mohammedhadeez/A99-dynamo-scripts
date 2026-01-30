## 2025-01-30 - ifcopenshell Attribute Extraction Overhead
**Learning:** Iterating `element.__dict__` in ifcopenshell entities includes `id` and `type` keys which are often bound methods or raise `AttributeError` when accessed via `getattr()`. This causes significant overhead (exception handling) and can produce garbage data (method string representations) in exports.
**Action:** Always filter out `id` and `type` keys when inspecting `element.__dict__` for serialization.
