## 2026-02-04 - IfcOpenShell Attribute Iteration
**Learning:** Iterating `element.__dict__.keys()` on `ifcopenshell` entities includes `id` and `type` which are costly to access (`id` is a bound method, `type` raises `AttributeError`). Skipping them improved performance by ~5% on a small dataset.
**Action:** Always filter `id` and `type` when iterating `ifcopenshell` element attributes for serialization.
