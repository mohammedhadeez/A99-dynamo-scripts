## 2024-05-23 - ifcopenshell Optimization
**Learning:** `element.get_info()` and `ifcopenshell.util.element.get_psets()` are significantly faster (~30-50%) and more robust than iterating `element.__dict__` and `element.IsDefinedBy` manual parsing. `get_psets()` also automatically unwraps values and handles Quantities, which manual parsing often misses.
**Action:** Always prefer `get_info()` and `get_psets()` for data extraction in ifcopenshell scripts.
