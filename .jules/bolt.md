## 2024-01-18 - ifcopenshell Performance Optimization
**Learning:** `element.get_info()` combined with `ifcopenshell.util.element.get_psets()` is significantly faster (~30% in tests) and cleaner than manually iterating `element.__dict__` and parsing `IsDefinedBy` relationships.
**Action:** When extracting data from IFC entities, always prefer the high-level utility functions provided by `ifcopenshell` over low-level attribute iteration.
