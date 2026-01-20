## 2024-05-23 - ifcopenshell attribute extraction
**Learning:** `element.__dict__` on SWIG-wrapped ifcopenshell objects is extremely inefficient and incomplete. `element.get_info()` is the correct and performant way to access attributes (300x faster for attribute access).
**Action:** Always use `element.get_info()` for ifcopenshell entity attribute extraction.
