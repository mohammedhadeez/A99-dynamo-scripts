## 2024-05-22 - get_info vs getattr in ifcopenshell
**Learning:** Contrary to some benchmarks, `element.get_info()` was found to be ~50% slower than iterating `__dict__` and using `getattr()` for attribute extraction on small datasets with `ifcopenshell` 0.8.4. This might be due to overhead in constructing a full dictionary or differences in C++ bindings.
**Action:** Profile before assuming `get_info()` is faster. For maximum performance, iterate `__dict__` but explicitly filter out problematic keys like `type` and `id` which cause expensive `AttributeError` exceptions.
