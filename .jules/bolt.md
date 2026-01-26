## 2024-05-22 - Initial Performance Assessment
**Learning:** Revit API's `doc.Settings.Categories` iteration is O(N). Repeated lookups for a list of categories (M) results in O(M*N) complexity.
**Action:** Implement O(N) map creation once, then O(1) lookup for each item, reducing total complexity to O(N + M). This is critical when toggling multiple categories or initializing the tool.
