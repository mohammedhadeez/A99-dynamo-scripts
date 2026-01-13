## 2025-01-13 - [Optimize IFC Property Extraction]
**Learning:** Iterating `element.__dict__` and manual `IsDefinedBy` traversal in `ifcopenshell` is both slower and less robust than using `ifcopenshell.util.element.get_psets()`.
**Action:** Always prefer `ifcopenshell.util.element` utilities for property extraction. It handles complex property types (Enumerated, List, etc.) that manual loops often miss.
