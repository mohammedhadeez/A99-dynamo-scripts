## 2025-02-18 - ifcopenshell Performance Patterns
**Learning:** `element.get_info()` is faster (~6%) and safer than iterating `element.__dict__` for attribute extraction.
**Action:** Always prefer `get_info()` when extracting all attributes of an IFC element.

**Learning:** `ifcopenshell.util.element.get_psets(element)` extracts significantly more data (including complex property types) than manual `IfcRelDefinesByProperties` traversal, with comparable or better performance per item.
**Action:** Use `get_psets()` for robust property extraction, but be aware it returns a nested dictionary structure that may need flattening.
