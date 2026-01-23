## 2025-05-23 - ifcopenshell attribute access
**Learning:** `element.get_info()` is ~80% faster than iterating `element.__dict__` and calling `getattr()` for `ifcopenshell` entities. `getattr()` can also fail on internal attributes like `type`, whereas `get_info()` returns them safely.
**Action:** Always use `element.get_info()` for bulk attribute extraction in `ifcopenshell`.
