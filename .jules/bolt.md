## 2025-02-03 - IFC Attribute Iteration Traps
**Learning:** In `ifcopenshell` (v0.8.4), iterating `element.__dict__` includes keys like `id` and `type`. `getattr(element, 'type')` raises an `AttributeError`, and `getattr(element, 'id')` returns a bound method. Blindly iterating and using `try/except` around `getattr` causes unnecessary overhead and can serialize method objects.
**Action:** When extracting data from IFC elements, explicitly filter out `id` and `type` keys before calling `getattr`.
