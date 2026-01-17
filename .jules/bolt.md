## 2025-01-17 - [IfcOpenShell Property Extraction]
**Learning:** Iterating `element.__dict__` and manually parsing `IsDefinedBy` relationships is inefficient and error-prone compared to using `element.get_info()` and `ifcopenshell.util.element.get_psets()`. The utility function `get_psets()` also automatically handles value unwrapping and different property types (SingleValue, EnumeratedValue, etc.), providing both performance and robustness.
**Action:** When extracting data from IFC elements, always use `get_info()` for direct attributes and `get_psets()` for property sets.
