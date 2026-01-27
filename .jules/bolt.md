## 2026-01-27 - ifcopenshell Attribute Extraction Overhead
**Learning:** In `ifcopenshell` (v0.8.4), iterating `element.__dict__.keys()` includes internal keys like `type` and `id` which cause `AttributeError` when accessed via `getattr(element, key)`. The `try-except` block to handle this adds significant overhead (~60% slowdown).
**Action:** Explicitly filter out `type` and `id` keys before calling `getattr` when extracting attributes from IFC elements.
