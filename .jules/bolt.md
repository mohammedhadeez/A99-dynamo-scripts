## 2025-02-14 - IfcOpenShell Property Extraction
**Learning:** `ifcopenshell.util.element.get_psets()` is significantly cleaner than manual iteration but extracts Quantities by default, which can be slower if not needed. Using `psets_only=True` restores speed parity with manual legacy loops while maintaining robustness (unwrapping values). `element.get_info()` is consistently faster (~3x) than iterating `element.__dict__` for attributes.
**Action:** Use `element.get_info()` for attributes. Use `get_psets(element, psets_only=True)` when quantities are not required to maximize performance.
