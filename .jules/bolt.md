## 2025-01-25 - ifcopenshell Attribute Extraction Optimization
**Learning:** In `ifcopenshell`, iterating `element.__dict__.keys()` and using `getattr()` is faster than `element.get_info()`, BUT `type` and `id` keys consistently cause `AttributeError`.
**Action:** Explicitly filter `attr in ('type', 'id')` before calling `getattr()` to avoid the significant overhead of `try...except` blocks in tight loops. This yielded a ~14% speedup (0.5s on a small file).
