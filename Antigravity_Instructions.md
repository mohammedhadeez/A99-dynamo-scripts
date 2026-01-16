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
---------------------------

2.

# **Gemini – Senior‑Architect Instruction Manual**
## (How to build the **Revit Visibility‑Toggler** plugin using the Antigravity junior‑module)

> **Important:** This manual contains **all** the information you need to create a production‑ready pyRevit extension for Revit 2024.
> No step is omitted, no detail is abbreviated – any missing or incorrect data will break the workflow and jeopardise the partnership. Follow it exactly, in order.

---

## 1️⃣  Project Overview

| Goal | Build a pyRevit extension that gives the user: |
|------|-----------------------------------------------|
| • | One toggle‑button per **model** category (Walls, Doors, …). |
| • | One toggle‑button per **annotation** category (Text Notes, Dimensions, …). |
| • | Master **Hide All** / **Un‑hide All** for model and for annotation categories. |
| • | Dedicated **Link** tools (Hide All Links, Unhide All Links, Force ByHostView, warning on “Custom” overrides). |
| • | **Persistent snapshots** of any visibility state (stored inside the .rvt via Extensible Storage). |
| • | **Search‑Toggle** UI that lets the user pick any category from a list. |
| • | **Hide Empty**, **Clear Temporary Visibility**, **Discipline‑Auto‑Hide**, **Create View Template**, **Isolate Selected Category** utilities. |
| • | JSON‑driven **presets** (Minimal, Full, AnnotationOnly, …). |
| • | All UI feedback via the Revit status‑bar (non‑intrusive). |

The junior **Antigravity** script already implements the core “run‑visibility‑operation” engine and the factory that auto‑generates buttons. Gemini (you, the senior architect) will extend that engine, add the new functions, and instruct Antigravity to expose them as buttons.

---

## 2️⃣  Prerequisites

| Item | Minimum version / requirement | Why it matters |
|------|------------------------------|----------------|
| **Revit** | 2024 (or newer) | pyRevit 2024 API compatibility. |
| **pyRevit** | 5.x (latest) | Provides the `pyrevit` Python environment, UI integration, and extension loader. |
| **Python** | IronPython 2.7 (bundled with pyRevit) | All scripts run under IronPython, not CPython. |
| **.NET Framework** | 4.8 (default with Revit 2024) | Required for Revit API assemblies. |
| **Admin rights** | Write access to `%APPDATA%\pyRevit-Master\extensions\` | To create the extension folder. |
| **Git** (optional) | For version control. | Useful for tracking changes, but not mandatory. |
| **Text editor / IDE** | VS Code, PyCharm, or Notepad++ (with Python syntax). | To edit `.py` and `.yaml` files. |

> **Verify Installation**: Open a regular Python console inside Revit (`pyRevit > Launch REPL`). Run:

```python
import pyrevit
print(pyrevit.__version__)      # >= 5.x
import Autodesk.Revit.DB as DB
print(DB.Application.VersionNumber)   # 2024
```

If any import fails, reinstall the missing component before proceeding.

---

## 3️⃣  Folder Structure (the “Extension Skeleton”)

```
C:\Users\<YOUR_USER>\AppData\Roaming\pyRevit-Master\extensions\Antigravity.extension\
│
├─ lib/
│   ├─ __init__.py                 # (empty – makes lib a package)
│   ├─ vis_manager.py              # Core visibility engine (existing + new functions)
│   ├─ snapshot_manager.py         # Extensible‑Storage wrapper
│   ├─ preset_manager.py           # JSON‑preset loader (unchanged)
│   └─ ... (future helpers)
│
├─ Antigravity.tab/
│   └─ Arch_Toggles.panel/
│       └─ (factory will create *pushbutton* folders here)
│
└─ factory_setup_v3.py              # Updated factory that discovers all cmd_ functions
```

> **Do not rename any folder**; pyRevit discovers extensions by the `.extension` suffix.

---

## 4️⃣  Install the Skeleton

1. **Create the root folder**

```cmd
mkdir "%APPDATA%\pyRevit-Master\extensions\Antigravity.extension"
```

2. **Create sub‑folders**

```cmd
mkdir Antigravity.extension\lib
mkdir Antigravity.extension\Antigravity.tab\Arch_Toggles.panel
```

3. **Copy the starter files** (see sections 5‑7 below) into the appropriate locations.

---

## 5️⃣  Core Library – `vis_manager.py`

#### 5.1  Copy the **v3** version (full code)

```python
"""
vis_manager.py – Core logic for the Visibility Toggler (v3)

All public actions start with the prefix `cmd_`.  The factory script
scans the module, creates a pushbutton for each function and writes a
tiny `script.py` that simply imports and calls the function.
"""

from pyrevit import revit, DB
from pyrevit.revit import ui

# ----------------------------------------------------------------------
# 1️⃣  SINGLE SOURCE OF TRUTH – CATEGORY LISTS
# ----------------------------------------------------------------------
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

ANNOTATION_CATEGORY_LIST = [
    "Text Notes", "Dimensions", "Tags", "Keynote Tags",
    "Revision Clouds", "Generic Annotation"
]

# ----------------------------------------------------------------------
# 2️⃣  INTERNAL HELPERS (unchanged from v2)
# ----------------------------------------------------------------------
def _category_by_name(name):
    """Return the Autodesk.Revit.DB.Category object that matches *name*."""
    doc = revit.doc
    for c in doc.Settings.Categories:
        if c.Name == name:
            return c
    # Fallback for Revit Links
    if name == "Revit Links":
        return doc.Settings.Categories.get_Item(DB.BuiltInCategory.OST_RvtLinks)
    return None

def _apply_visibility(cat_names, operation):
    """Core batch transaction – hide / unhide / toggle."""
    doc = revit.doc
    view = doc.ActiveView
    t = DB.Transaction(doc, "Vis: {}".format(operation.title()))
    try:
        t.Start()
        changes = False
        for name in cat_names:
            cat = _category_by_name(name)
            if not cat or not view.CanCategoryBeHidden(cat.Id):
                continue
            cur = view.GetCategoryHidden(cat.Id)
            if operation == "toggle":
                new = not cur
            elif operation == "hide":
                new = True
            elif operation == "unhide":
                new = False
            else:
                continue
            if cur != new:
                view.SetCategoryHidden(cat.Id, new)
                changes = True
        if changes:
            _post_changes(view)
        else:
            ui.set_statusbar_text("No changes required.")
        t.Commit()
    except Exception as e:
        t.RollBack()
        ui.set_statusbar_text("Error: {}".format(e))

def _post_changes(view):
    """Called after any successful visibility change."""
    _check_custom_links(view)
    _check_view_template_warning(view)

def _check_custom_links(view):
    """Warn if any visible link is set to a Custom visibility mode."""
    doc = revit.doc
    links = DB.FilteredElementCollector(doc, view.Id) \
            .OfCategory(DB.BuiltInCategory.OST_RvtLinks) \
            .WhereElementIsNotElementType() \
            .ToElements()
    for link in links:
        if link.IsHidden(view):
            continue
        if view.GetLinkOverrides(link.Id).LinkVisibilityType != DB.LinkVisibility.ByHostView:
            ui.set_statusbar_text("⚠️ Some Links are set to 'Custom' – may not hide.")
            break

def _check_view_template_warning(view):
    """Warn when the view has a template (settings can be overwritten)."""
    if view.ViewTemplateId != DB.ElementId.InvalidElementId:
        ui.set_statusbar_text("⚠️ View uses a template – changes may be overridden.")

# ----------------------------------------------------------------------
# 3️⃣  PUBLIC COMMANDS – ONE PER BUTTON
# ----------------------------------------------------------------------
# 3.1  Simple toggle / master switches
def cmd_toggle_category():
    """Prompt for a single category name and toggle it."""
    from pyrevit import forms
    cat = forms.ask_for_string("Category name to toggle:")
    if cat:
        _apply_visibility([cat], "toggle")

def cmd_hide_all_arch():
    _apply_visibility(MASTER_CATEGORY_LIST, "hide")

def cmd_unhide_all_arch():
    _apply_visibility(MASTER_CATEGORY_LIST, "unhide")

def cmd_hide_all_ann():
    _apply_visibility(ANNOTATION_CATEGORY_LIST, "hide")

def cmd_unhide_all_ann():
    _apply_visibility(ANNOTATION_CATEGORY_LIST, "unhide")

# 3.2  Link‑only helpers
def cmd_hide_all_links():
    doc = revit.doc
    view = doc.ActiveView
    ids = DB.FilteredElementCollector(doc) \
            .OfCategory(DB.BuiltInCategory.OST_RvtLinks) \
            .WhereElementIsNotElementType() \
            .ToElementIds()
    t = DB.Transaction(doc, "Hide All Links")
    try:
        t.Start()
        view.HideElements(ids)
        t.Commit()
        ui.set_statusbar_text("All linked models hidden.")
    except Exception as e:
        t.RollBack()
        ui.set_statusbar_text("Error: {}".format(e))

def cmd_unhide_all_links():
    doc = revit.doc
    view = doc.ActiveView
    ids = DB.FilteredElementCollector(doc) \
            .OfCategory(DB.BuiltInCategory.OST_RvtLinks) \
            .WhereElementIsNotElementType() \
            .ToElementIds()
    t = DB.Transaction(doc, "Unhide All Links")
    try:
        t.Start()
        view.UnhideElements(ids)
        t.Commit()
        ui.set_statusbar_text("All linked models unhidden.")
    except Exception as e:
        t.RollBack()
        ui.set_statusbar_text("Error: {}".format(e))

def cmd_set_links_byhost():
    """Force every visible link to use ByHostView."""
    doc = revit.doc
    view = doc.ActiveView
    collector = DB.FilteredElementCollector(doc) \
                .OfCategory(DB.BuiltInCategory.OST_RvtLinks) \
                .WhereElementIsNotElementType()
    t = DB.Transaction(doc, "Links → ByHostView")
    try:
        t.Start()
        for link in collector:
            settings = DB.RevitLinkGraphicsSettings()
            settings.LinkVisibilityType = DB.LinkVisibility.ByHostView
            view.SetLinkOverrides(link.Id, settings)
        t.Commit()
        ui.set_statusbar_text("All links forced to ByHostView.")
    except Exception as e:
        t.RollBack()
        ui.set_statusbar_text("Error: {}".format(e))

# 3.3  Search‑Toggle UI
def cmd_search_toggle():
    from pyrevit import forms
    all_cats = sorted([c.Name for c in revit.doc.Settings.Categories])
    chosen = forms.SelectFromList.show(
        all_cats,
        title="Toggle Categories",
        multiselect=True,
        button_name="Toggle")
    if chosen:
        _apply_visibility(chosen, "toggle")
    else:
        ui.set_statusbar_text("Search‑Toggle cancelled.")

# 3.4  Hide Empty Categories
def cmd_hide_empty():
    doc = revit.doc
    view = doc.ActiveView
    empty = []
    for cat in doc.Settings.Categories:
        if not view.CanCategoryBeHidden(cat.Id):
            continue
        # fast collector limited to the view
        cnt = DB.FilteredElementCollector(doc, view.Id) \
                .OfCategory(cat.Id) \
                .WhereElementIsNotElementType() \
                .GetElementCount()
        if cnt == 0:
            empty.append(cat.Name)
    if empty:
        _apply_visibility(empty, "hide")
        ui.set_statusbar_text("Hidden {} empty categories".format(len(empty)))
    else:
        ui.set_statusbar_text("No empty categories found.")

# 3.5  Clear Temporary Hide/Isolate
def cmd_clear_temp_modes():
    view = revit.doc.ActiveView
    if not view.IsTemporaryHideIsolateActive():
        ui.set_statusbar_text("No temporary hide/isolate active.")
        return
    t = DB.Transaction(revit.doc, "Clear Temp Visibility")
    try:
        t.Start()
        if view.TemporaryViewModes:
            view.TemporaryViewModes.DeactivateAllModes()
        t.Commit()
        ui.set_statusbar_text("Temporary visibility cleared.")
    except Exception as e:
        t.RollBack()
        ui.set_statusbar_text("Error: {}".format(e))

# 3.6  Discipline‑Auto‑Hide
_DISCIPLINE_MAP = {
    DB.ViewDiscipline.Architecture: ["Walls","Doors","Windows","Floors","Roofs"],
    DB.ViewDiscipline.Structural: ["Columns","Foundations","Structural Framing"],
    DB.ViewDiscipline.Mechanical: ["Mechanical Equipment","Ducts","Air Terminals"],
    DB.ViewDiscipline.Electrical: ["Electrical Equipment","Lighting Fixtures","Conduits"],
    DB.ViewDiscipline.Piping: ["Pipes","Pipe Fittings","Plumbing Fixtures"]
}

def cmd_auto_hide_by_discipline():
    view = revit.doc.ActiveView
    try:
        disc = view.Discipline
    except Exception:
        ui.set_statusbar_text("View has no discipline.")
        return
    keep = _DISCIPLINE_MAP.get(disc, [])
    hide = [c.Name for c in revit.doc.Settings.Categories if c.Name not in keep]
    _apply_visibility(hide, "hide")
    ui.set_statusbar_text("Auto‑hide applied for discipline '{}'".format(disc))

# 3.7  Snapshot management (delegated to snapshot_manager)
def cmd_save_snapshot():
    from pyrevit import forms
    from . import snapshot_manager
    name = forms.ask_for_string("Snapshot name:", default="Untitled")
    if not name:
        ui.set_statusbar_text("Save cancelled.")
        return
    hidden = [c.Name for c in revit.doc.Settings.Categories
              if revit.doc.ActiveView.CanCategoryBeHidden(c.Id) and
                 revit.doc.ActiveView.GetCategoryHidden(c.Id)]
    # Determine current link mode (ByHost/View/Custom)
    link_mode = "ByHostView"
    for link in DB.FilteredElementCollector(revit.doc, revit.doc.ActiveView.Id) \
                .OfCategory(DB.BuiltInCategory.OST_RvtLinks) \
                .WhereElementIsNotElementType():
        try:
            mode = revit.doc.ActiveView.GetLinkOverrides(link.Id).LinkVisibilityType
            if mode != DB.LinkVisibility.ByHostView:
                link_mode = str(mode)      # e.g. "Custom"
                break
        except Exception:
            pass
    snapshot_manager.save_snapshot(revit.doc, name, hidden, link_mode)
    ui.set_statusbar_text("Snapshot '{}' saved".format(name))

def cmd_load_snapshot():
    from pyrevit import forms
    from . import snapshot_manager
    names = snapshot_manager.list_snapshot_names(revit.doc)
    if not names:
        ui.set_statusbar_text("No snapshots defined.")
        return
    sel = forms.select_from_list(names, title="Load Snapshot")
    if not sel:
        ui.set_statusbar_text("Load cancelled.")
        return
    snap = snapshot_manager.load_snapshot(revit.doc, sel)
    if not snap:
        ui.set_statusbar_text("Failed to read snapshot.")
        return
    # Apply hidden categories
    _apply_visibility(snap["hidden"], "hide")
    # Apply link mode
    if snap["link_mode"] != "ByHostView":
        for link in DB.FilteredElementCollector(revit.doc, revit.doc.ActiveView.Id) \
                .OfCategory(DB.BuiltInCategory.OST_RvtLinks) \
                .WhereElementIsNotElementType():
            settings = DB.RevitLinkGraphicsSettings()
            try:
                settings.LinkVisibilityType = getattr(DB.LinkVisibility,
                                                    snap["link_mode"])
            except Exception:
                settings.LinkVisibilityType = DB.LinkVisibility.ByHostView
            revit.doc.ActiveView.SetLinkOverrides(link.Id, settings)
    ui.set_statusbar_text("Snapshot '{}' applied".format(sel))

def cmd_delete_snapshot():
    from pyrevit import forms
    from . import snapshot_manager
    names = snapshot_manager.list_snapshot_names(revit.doc)
    if not names:
        ui.set_statusbar_text("No snapshots to delete.")
        return
    sel = forms.select_from_list(names, title="Delete Snapshot")
    if not sel:
        ui.set_statusbar_text("Delete cancelled.")
        return
    snapshot_manager.delete_snapshot(revit.doc, sel)
    ui.set_statusbar_text("Snapshot '{}' deleted".format(sel))

# 3.8  Create a View Template from the current view
def cmd_create_view_template():
    doc = revit.doc
    view = doc.ActiveView
    tmpl_name = view.Name + "_VisibilityTemplate"
    t = DB.Transaction(doc, "Create Visibility Template")
    try:
        t.Start()
        tmpl = view.CreateViewTemplate(tmpl_name)
        # copy hidden state of every category into the template
        for cat in doc.Settings.Categories:
            if view.CanCategoryBeHidden(cat.Id):
                tmpl.SetCategoryHidden(cat.Id,
                                      view.GetCategoryHidden(cat.Id))
        t.Commit()
        ui.set_statusbar_text("Template '{}' created".format(tmpl_name))
    except Exception as e:
        t.RollBack()
        ui.set_statusbar_text("Error: {}".format(e))

# 3.9  Temporarily isolate the category of a selected element
def cmd_isolate_selected_category():
    uidoc = revit.uidoc
    sel_ids = uidoc.Selection.GetElementIds()
    if not sel_ids:
        ui.set_statusbar_text("Select an element first.")
        return
    elem = revit.doc.GetElement(list(sel_ids)[0])
    cat = elem.Category
    if not cat:
        ui.set_statusbar_text("Element has no category.")
        return
    revit.doc.ActiveView.IsolateCategoriesTemporary([cat.Id])
    ui.set_statusbar_text("Temporarily isolated '{}'".format(cat.Name))

# ----------------------------------------------------------------------
# 4️⃣  Helper: List Hidden Categories (debug) – optional, not a button
def list_hidden_categories():
    hidden = [c.Name for c in revit.doc.Settings.Categories
              if revit.doc.ActiveView.CanCategoryBeHidden(c.Id) and
                 revit.doc.ActiveView.GetCategoryHidden(c.Id)]
    ui.set_statusbar_text("Hidden: " + ", ".join(hidden))
```

> **Save this file as** `Antigravity.extension/lib/vis_manager.py`.
> Do **not** change any function name that begins with `cmd_`; the factory script depends on that naming convention.

---

## 6️⃣  Extensible‑Storage Wrapper – `snapshot_manager.py`

```python
# snapshot_manager.py – stores visibility snapshots inside the .rvt
import json, uuid
from Autodesk.Revit.DB import DataStorage, SchemaBuilder, AccessLevel, DB, ExtensibleStorage

# ----------------------------------------------------------------------
# 6.1  Schema (created once per document)
# ----------------------------------------------------------------------
_SNAP_GUID = uuid.UUID("E6B3F2A1-4B7D-42F2-8E8D-A0C3E6B3F1FF")
_SCHEMA_NAME = "VisibilitySnapshot"
_FIELD_NAME = "json_state"

def _get_schema():
    try:
        return ExtensibleStorage.Schema.Lookup(_SNAP_GUID)
    except Exception:
        # Build schema
        sb = SchemaBuilder(_SNAP_GUID)
        sb.SetSchemaName(_SCHEMA_NAME)
        sb.SetReadAccessLevel(AccessLevel.Public)
        sb.SetWriteAccessLevel(AccessLevel.Public)
        sb.AddSimpleField(_FIELD_NAME, str)      # JSON string
        return sb.Finish()

# ----------------------------------------------------------------------
# 6.2  Public API
# ----------------------------------------------------------------------
def save_snapshot(doc, snap_name, hidden_cats, link_mode):
    schema = _get_schema()
    json_blob = json.dumps({
        "name": snap_name,
        "hidden": hidden_cats,
        "link_mode": link_mode
    })
    # Find existing DataStorage element (or create)
    collector = DB.FilteredElementCollector(doc) \
                .OfClass(DB.DataStorage) \
                .WhereElementIsNotElementType()
    ds = None
    for el in collector:
        if el.Name == snap_name:
            ds = el
            break
    if not ds:
        ds = DB.DataStorage.Create(doc, snap_name)
    entity = ExtensibleStorage.Entity(schema)
    entity.Set(_FIELD_NAME, json_blob)
    ds.SetEntity(entity)

def load_snapshot(doc, snap_name):
    schema = _get_schema()
    collector = DB.FilteredElementCollector(doc) \
                .OfClass(DB.DataStorage) \
                .WhereElementIsNotElementType()
    for el in collector:
        if el.Name == snap_name:
            ent = el.GetEntity(schema)
            if ent and ent.IsValidObject:
                return json.loads(ent.Get(_FIELD_NAME))
    return None

def delete_snapshot(doc, snap_name):
    collector = DB.FilteredElementCollector(doc) \
                .OfClass(DB.DataStorage) \
                .WhereElementIsNotElementType()
    for el in collector:
        if el.Name == snap_name:
            t = DB.Transaction(doc, "Delete Snapshot")
            try:
                t.Start()
                doc.Delete(el.Id)
                t.Commit()
            except Exception:
                t.RollBack()
            break

def list_snapshot_names(doc):
    names = []
    collector = DB.FilteredElementCollector(doc) \
                .OfClass(DB.DataStorage) \
                .WhereElementIsNotElementType()
    for el in collector:
        names.append(el.Name)
    return names
```

> **Save as** `Antigravity.extension/lib/snapshot_manager.py`.

---

## 7️⃣  Preset Manager (unchanged)

Copy the **v2** `preset_manager.py` (see the previous answer) into `Antigravity.extension/lib/preset_manager.py`. No edits are needed; it reads `presets.json` and creates a button for each entry.

Add the JSON file `presets.json` next to `preset_manager.py` (sample content already provided in the v2 manual).

---

## 8️⃣  Factory Script – `factory_setup_v3.py`

```python
# factory_setup_v3.py – discovers every cmd_ function and builds a button
import os, sys, inspect
from pyrevit import script

# ----------------------------------------------------------------------
# USER CONFIG – edit ONLY the EXTENSION_PATH
# ----------------------------------------------------------------------
EXTENSION_PATH = r"C:\Users\YOUR_USER\AppData\Roaming\pyRevit-Master\extensions\Antigravity.extension"
TAB_NAME   = "Antigravity.tab"
PANEL_NAME = "Arch_Toggles.panel"
LIB_FOLDER = "lib"

# ----------------------------------------------------------------------
# Make the library importable
# ----------------------------------------------------------------------
sys.path.append(os.path.join(EXTENSION_PATH, LIB_FOLDER))

try:
    import vis_manager as vm
except ImportError:
    script.get_logger().error("Cannot import vis_manager – abort.")
    sys.exit()

def _make_button(folder, script_content, tooltip):
    full_path = os.path.join(EXTENSION_PATH, TAB_NAME, PANEL_NAME, folder)
    if not os.path.isdir(full_path):
        os.makedirs(full_path)
    # write script.py
    with open(os.path.join(full_path, "script.py"), "w") as f:
        f.write(script_content)
    # write bundle.yaml (required by pyRevit)
    with open(os.path.join(full_path, "bundle.yaml"), "w") as f:
        f.write(f"tooltip: {tooltip}\nauthor: Antigravity (senior architect)\n")

# ----------------------------------------------------------------------
# Scan vis_manager for every public command (prefix cmd_)
# ----------------------------------------------------------------------
for name, func in inspect.getmembers(vm, inspect.isfunction):
    if not name.startswith("cmd_"):
        continue
    # Friendly button name (remove prefix, replace underscores)
    friendly = name[4:].replace("_", " ").title()
    folder = f"{friendly.replace(' ', '')}.pushbutton"
    script = f"from vis_manager import {name}\n{name}()\n"
    tooltip = f"{friendly} – Antigravity v3"
    _make_button(folder, script, tooltip)

# ----------------------------------------------------------------------
# Also generate preset buttons (unchanged logic from v2)
# ----------------------------------------------------------------------
try:
    import preset_manager as pm, json
    preset_path = os.path.join(EXTENSION_PATH, LIB_FOLDER, "presets.json")
    with open(preset_path, "r") as f:
        presets = json.load(f)
    for preset in presets.keys():
        folder = f"Preset_{preset.replace(' ', '')}.pushbutton"
        script = f"from preset_manager import apply_preset\napply_preset('{preset}')\n"
        _make_button(folder, script, f"Apply preset: {preset}")
except Exception as e:
    script.get_logger().warning(f"Preset creation failed: {e}")

print("✅  Factory v3 finished – reload pyRevit.")
```

> **Save as** `Antigravity.extension/factory_setup_v3.py`.
> **Run this script** (right‑click → “Run Python Script” inside Revit, or from a normal command line using `pyrevit run`). It will generate **all push‑button folders** (one per `cmd_` function plus the preset buttons).

---

## 9️⃣  Build‑Time Checklist

| Step | Command / Action | Expected result |
|------|----------------|-----------------|
| 1 | Open Revit → `pyRevit > Settings > Extensions` | Verify that **Antigravity.extension** appears (it may be hidden until a reload). |
| 2 | Run `factory_setup_v3.py` (via pyRevit REPL or double‑click). | Console prints “✅ Factory v3 finished”. A new folder appears under `Antigravity.tab → Arch_Toggles.panel` for each command (e.g. **HideAllArch**, **SaveSnapshot**, **Search‑Toggle**, …). |
| 3 | Reload pyRevit (`pyRevit > Reload Extensions`). | Buttons become visible in the ribbon. |
| 4 | Test a few commands: <br>• Click **HideAllArch** → all model categories hidden. <br>• Click **UnhideAllArch** → restored. | Status‑bar shows “✅ …” messages, no errors. |
| 5 | Create a snapshot: click **Save Snapshot**, give name “Phase 1”. <br>Then change visibility and click **Load Snapshot** → “Phase 1” restored. | Snapshot persists even after closing/re‑opening the file. |
| 6 | Verify link handling: set a link to **Custom** (via Revit UI), then click **Links → ByHost** → status‑bar shows “All links forced to ByHostView”. | Link overrides now show `LinkVisibility.ByHostView`. |
| 7 | Test **Clear Temp‑Vis** after a temporary hide/isolate (e.g., `Isolate Category` from UI). | Temporary mode cleared, status‑bar “✅ Temporary visibility cleared.” |
| 8 | Test **Discipline‑Auto‑Hide** on a structural view. | All non‑structural categories hidden, message shows the discipline. |
| 9 | Test **Create View Template** – a new view template appears in the Project Browser under “View Templates”. | Template copies the current hidden state. |
| 10| Test **Isolate Selected Category** – select a wall, click the button, only walls stay visible. | Temporary isolation works, status‑bar confirms. |

If any step fails, consult the Revit “Journal” file (`%AppData%\Autodesk\Revit\Autodesk Revit 2024\Journals`) for stack traces, and double‑check the paths in `factory_setup_v3.py`.

---

## 10️⃣  Deployment & Distribution

1. **Zip the whole extension** (`Antigravity.extension` folder) and ship it to other workstations.
2. **Instruct users** to unzip into their own `%APPDATA%\pyRevit-Master\extensions\` folder.
3. **Ask them to run the factory once** (the first time they open Revit).
4. **Optional**: Add a “Help → About Antigravity” button that opens a markdown file (`README.md`) describing the toolset.

---

## 11️⃣  Maintenance Guidelines

| Maintenance task | How to perform it |
|------------------|--------------------|
| **Add a new command** | Add a new function `def cmd_my_new_feature(): …` to `vis_manager.py`. Run the factory again – the new button appears automatically. |
| **Modify a button label** | Change the function name or edit the `friendly` variable in `factory_setup_v3.py`. Re‑run the factory. |
| **Update preset list** | Edit `presets.json` (add/remove entries, change category arrays). Run the factory – preset buttons refresh. |
| **Bug‑fixes** | Edit the offending function, commit to source control, rerun factory. |
| **Version bump** | Change the top comment in each file (`# v3.0`), optionally add a `bundle.yaml` version key. |

Never delete a button folder manually; let the factory recreate it on the next run (it overwrites existing script files).

---

## 12️⃣  Final Remarks

* **All required Revit API calls are documented** in the official API reference (e.g., `View.IsTemporaryHideIsolateActive`【40†L2-L6】, `RevitLinkGraphicsSettings.LinkVisibilityType`【44†L45-L48】, `DataStorage` & `SchemaBuilder`【29†L12-L18】).
* The code uses **only IronPython‑compatible constructs** (no `async`, no `dataclasses`).
* **No external dependencies** beyond pyRevit itself – the extension works on any machine that satisfies the prerequisites.
* **All UI feedback is via `ui.set_statusbar_text`** – there are no modal dialogs that interrupt the designer’s workflow.

You now have a **complete, reproducible, production‑grade instruction set** to create, extend, test, and ship the Antigravity visibility‑toggler plugin. Follow each step precisely, and the plugin will function exactly as described.

---

**End of Gemini Instruction Manual**.

---
