# Project: Revit Visibility Toggler (Antigravity Protocol)

## 1. Project Objective

**Goal:** Create a pyRevit extension that generates individual visibility toggle buttons for specific Architecture Model Categories and Annotation Categories in Revit 2024.
**Core Features:**

* **Individual Toggles:** One button per category (e.g., "Toggle Walls", "Toggle Doors").
* **Master Controls:** "Hide All" and "Unhide All" buttons.
* **Linked Model Support:** Toggles `OST_RvtLinks` and warns if links are set to "Custom" display.
* **Minimal Intervention:** Automated folder/script generation using a Factory script.
* **Platform:** IronPython (pyRevit).

## 2. Logical Roadmap & Workflow

**Antigravity Agent Instructions:**

1. **Analyze Structure:** Understand the separation between "The Brain" (Shared Logic Library) and "The Factory" (Button Generator).
2. **File System Setup:** Create the directory tree `Antigravity.extension/lib/` for the library and `Antigravity.extension/Antigravity.tab/Arch_Toggles.panel/` for the tools.
3. **Deploy Logic:** Write `vis_manager.py` to the `lib` folder. This is the single source of truth.
4. **Execute Automation:** Run `factory_setup.py` locally to generate the 30+ tool folders automatically.
5. **Validation:** Ensure `ui.set_statusbar_text` is used for warnings to minimize workflow disruption.

---

## 3. Code Repository

### Part A: The Brain (Shared Logic)

**File Name:** `vis_manager.py`
**Location:** `.../Antigravity.extension/lib/vis_manager.py`
**Description:** Contains the Master Category List, transaction handling, view template checks, and the status bar warning system.

```python
"""
Manager script: Category Toggles, Link Warnings, and Master Switches.
Designed for Antigravity automated workflow.
"""
from pyrevit import revit, DB
from pyrevit.revit import ui

# --- SINGLE SOURCE OF TRUTH ---
# Master list used by both the toggler logic and the factory generator
MASTER_CATEGORY_LIST = [
    "Areas", "Casework", "Ceilings", "Columns", "Curtain Panels",
    "Curtain Systems", "Curtain Wall Mullions", "Doors", "Entourage",
    "Floors", "Furniture", "Furniture Systems", "Generic Models",
    "Mass", "Parking", "Parts", "Planting", "Railings", "Ramps",
    "Roads", "Roofs", "Rooms", "Shaft Openings", "Site",
    "Specialty Equipment", "Stairs", "Topography", "Toposolids",
    "Walls", "Windows", "Grids", "Levels", "Reference Planes",
    "Revit Links"
]

def toggle_category_visibility(category_name):
    """Toggles a single category."""
    run_visibility_operation([category_name], operation="toggle")

def set_all_visibility(should_hide):
    """
    Master Switch.
    should_hide = True -> Hides everything in the list.
    should_hide = False -> Unhides everything in the list.
    """
    mode = "hide" if should_hide else "unhide"
    run_visibility_operation(MASTER_CATEGORY_LIST, operation=mode)

def run_visibility_operation(cat_list, operation):
    """
    Core logic handling the transaction and errors.
    operation options: 'toggle', 'hide', 'unhide'
    """
    doc = revit.doc
    view = doc.ActiveView

    # Start ONE Transaction for the whole batch
    t_name = "Vis: " + ("Master Switch" if len(cat_list) > 1 else cat_list[0])
    t = DB.Transaction(doc, t_name)

    try:
        t.Start()
        changes_made = False

        for cat_name in cat_list:
            # 1. Find Category
            target_cat = None
            for c in doc.Settings.Categories:
                if c.Name == cat_name:
                    target_cat = c
                    break

            # Fallback for Revit Links specifically
            if not target_cat and cat_name == "Revit Links":
                target_cat = doc.Settings.Categories.get_Item(DB.BuiltInCategory.OST_RvtLinks)

            if not target_cat:
                continue

            # 2. Apply Visibility
            if view.CanCategoryBeHidden(target_cat.Id):
                current_state = view.GetCategoryHidden(target_cat.Id)

                new_state = current_state # Default no change
                if operation == "toggle":
                    new_state = not current_state
                elif operation == "hide":
                    new_state = True
                elif operation == "unhide":
                    new_state = False

                # Only touch it if we need to change it
                if current_state != new_state:
                    view.SetCategoryHidden(target_cat.Id, new_state)
                    changes_made = True

        # 3. Warning Check (Only if we actually changed something)
        if changes_made:
            check_for_custom_links(doc, view)
        else:
            ui.set_statusbar_text("No changes made (Categories might already be in that state).")

        t.Commit()

    except Exception as e:
        t.RollBack()
        print("Error: {}".format(e))

def check_for_custom_links(doc, view):
    """
    Scans visible links. If any are NOT 'By Host',
    writes a warning to the Status Bar.
    """
    links = DB.FilteredElementCollector(doc, view.Id)\
              .OfCategory(DB.BuiltInCategory.OST_RvtLinks)\
              .WhereElementIsNotElementType()\
              .ToElements()

    found_custom = False
    for link in links:
        if link.IsHidden(view): continue
        # Check Display Settings: 0=ByHost, 1=ByLink, 2=Custom
        if view.GetLinkOverrides(link.Id).LinkVisibilityType != DB.LinkVisibility.ByHostView:
            found_custom = True
            break

    if found_custom:
        # Subtle status bar warning (disappears on mouse move)
        ui.set_statusbar_text("⚠️ Warning: Some Links are set to 'Custom' and may not hide.")

```

---

### Part B: The Factory (Generator Script)

**File Name:** `factory_setup.py`
**Location:** Root of extension or any temporary folder.
**Action:** Run once to build the extension structure.
**Configuration:** Agent must update `EXTENSION_PATH` to the correct local directory.

```python
import os
import sys

# --- CONFIGURATION ---
# UPDATE THIS PATH to your pyRevit extension folder
EXTENSION_PATH = r"C:\Users\YOUR_USER\AppData\Roaming\pyRevit-Master\extensions\Antigravity.extension"
TAB_NAME = "Antigravity.tab"
PANEL_NAME = "Arch_Toggles.panel"
LIB_FOLDER = "lib"

# --- IMPORT LOGIC ---
# Append lib path to access the Master List from vis_manager
sys.path.append(os.path.join(EXTENSION_PATH, LIB_FOLDER))

try:
    from vis_manager import MASTER_CATEGORY_LIST
except ImportError:
    print("CRITICAL ERROR: Could not find vis_manager.py in the lib folder.")
    print("Ensure Part A (The Brain) is saved before running Part B (The Factory).")
    sys.exit()

def create_button(folder_name, script_content, tooltip_text):
    full_path = os.path.join(EXTENSION_PATH, TAB_NAME, PANEL_NAME, folder_name)

    if not os.path.exists(full_path):
        os.makedirs(full_path)
        print("Created: " + folder_name)

    with open(os.path.join(full_path, "script.py"), "w") as f:
        f.write(script_content)

    yaml_content = "tooltip: {}\nauthor: Antigravity\n".format(tooltip_text)
    with open(os.path.join(full_path, "bundle.yaml"), "w") as f:
        f.write(yaml_content)

print("--- INITIALIZING FACTORY ---")

# 1. GENERATE INDIVIDUAL BUTTONS
for cat in MASTER_CATEGORY_LIST:
    clean_name = cat.replace(" ", "")
    folder = "Toggle{}.pushbutton".format(clean_name)
    script = "from vis_manager import toggle_category_visibility\n"
    script += "toggle_category_visibility('{}')\n".format(cat)
    create_button(folder, script, "Toggle " + cat)

# 2. GENERATE MASTER 'HIDE ALL' BUTTON
create_button(
    folder_name="HideAllArch.pushbutton",
    script_content="from vis_manager import set_all_visibility\nset_all_visibility(True)\n",
    tooltip_text="Hide ALL Architecture Categories"
)

# 3. GENERATE MASTER 'UNHIDE ALL' BUTTON
create_button(
    folder_name="UnhideAllArch.pushbutton",
    script_content="from vis_manager import set_all_visibility\nset_all_visibility(False)\n",
    tooltip_text="Unhide ALL Architecture Categories"
)

print("--- FACTORY COMPLETE. RELOAD PYREVIT ---")

```

## 4. Final Deployment Steps for Antigravity

1. **Structure:** Ensure directory `Antigravity.extension/lib` exists.
2. **Save:** Save `vis_manager.py` in `lib`.
3. **Run:** Execute `factory_setup.py`.
4. **Reload:** Reload pyRevit.
5. **Assign:** User will manually assign keyboard shortcuts (KS) in Revit (e.g., `VVW`, `VVD`, `HAA`).
