## 2026-02-02 - IfcOpenShell Attribute Extraction Overhead
**Learning:** `ifcopenshell` element attributes 'id' and 'type' appear in `__dict__` but cause issues: 'type' raises `AttributeError` on access, and 'id' returns a bound method (useless for data export). Iterating `__dict__` keys without skipping these causes significant exception handling overhead and data pollution.
**Action:** Explicitly skip 'id' and 'type' when iterating `element.__dict__` for serialization.
