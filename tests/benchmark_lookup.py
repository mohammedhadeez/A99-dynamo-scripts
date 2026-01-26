
import sys
import os
import time
from unittest.mock import MagicMock

# --- MOCK SETUP ---
class MockCategory:
    def __init__(self, name, id_val):
        self.Name = name
        self.Id = id_val
    def __repr__(self):
        return f"<Category {self.Name}>"

class MockCategories:
    def __init__(self, categories):
        self._cats = categories

    def __iter__(self):
        # Simulate slight overhead of marshaling
        # time.sleep(0.000001)
        return iter(self._cats)

    def get_Item(self, key):
        # Placeholder
        pass

# Create dataset
# 5000 categories total
all_cats = [MockCategory(f"Generic Cat {i}", i) for i in range(5000)]
# Add our targets
target_names = [
    "Walls", "Doors", "Windows", "Roofs", "Floors",
    "Ceilings", "Columns", "Casework", "Furniture", "Planting",
    "Light Fixtures", "Plumbing Fixtures", "Specialty Equipment",
    "Mechanical Equipment", "Electrical Equipment", "Generic Models",
    "Mass", "Site", "Parking", "Roads"
]
for i, name in enumerate(target_names):
    all_cats.append(MockCategory(name, 10000+i))

mock_doc = MagicMock()
mock_doc.Settings.Categories = MockCategories(all_cats)
mock_doc.ActiveView.CanCategoryBeHidden.return_value = True
mock_doc.ActiveView.GetCategoryHidden.return_value = False

# Mock pyRevit modules
mock_pyrevit = MagicMock()
mock_revit_module = MagicMock()
mock_revit_module.doc = mock_doc

mock_db = MagicMock()
mock_db.Transaction = MagicMock()

sys.modules['pyrevit'] = mock_pyrevit
sys.modules['pyrevit.revit'] = mock_revit_module
sys.modules['Autodesk.Revit.DB'] = mock_db

# --- IMPORT SYSTEM UNDER TEST ---
sys.path.append(os.path.abspath("Antigravity.extension/lib"))
import vis_manager

# --- BENCHMARK ---
def run_benchmark():
    # We want to toggle the target list multiple times to simulate heavy usage or just the fact that
    # finding 20 items in 5000 linearly is slow.

    # Let's say we toggle all architecture categories (defined in vis_manager)
    # The 'MASTER_CATEGORY_LIST' has about 34 items.

    # We will invoke _apply_visibility directly
    cats_to_toggle = vis_manager.MASTER_CATEGORY_LIST

    # Repeat 10 times to get measurable numbers
    start_time = time.time()
    for _ in range(10):
        vis_manager._apply_visibility(cats_to_toggle, "toggle")
    end_time = time.time()

    duration = end_time - start_time
    print(f"Benchmark Duration (10 runs): {duration:.4f} seconds")
    return duration

if __name__ == "__main__":
    run_benchmark()
