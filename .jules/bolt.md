## 2025-01-22 - IfcOpenShell Attribute Access
**Learning:** Iterating `element.__dict__` on `ifcopenshell` entities is slow (~30% overhead) and risky as it exposes internal Python wrappers. `element.get_info()` is the optimized, idiomatic way to retrieve all attributes in bulk.
**Action:** Always prefer `element.get_info()` for bulk attribute retrieval in IFC scripts.
