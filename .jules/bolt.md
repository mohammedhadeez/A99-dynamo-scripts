## 2024-05-23 - [IfcOpenShell Attribute Extraction Pitfalls]
**Learning:** In `ifcopenshell` (v0.8.4), iterating `element.__dict__` to extract attributes contains pitfalls. The `id` key returns a bound method (causing serialization issues and garbage data) and the `type` key raises an `AttributeError` when accessed via `getattr` (causing performance degradation due to exception handling).
**Action:** When extracting attributes from `ifcopenshell` elements using `__dict__`, always filter out `id` and `type` keys explicitly before accessing them.
