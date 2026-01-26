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
def _apply_visibility(cat_names, operation):
    """Core batch transaction – hide / unhide / toggle."""
    doc = revit.doc
    view = doc.ActiveView
    t = DB.Transaction(doc, "Vis: {}".format(operation.title()))

    # ⚡ Bolt Optimization: Build Category Map once
    # to avoid O(M*N) lookup in the loop.
    # This reduces complexity to O(N + M).
    all_cats = {c.Name: c for c in doc.Settings.Categories}

    try:
        t.Start()
        changes = False
        for name in cat_names:
            # Lookup from map
            cat = all_cats.get(name)

            # Fallback for Revit Links
            if not cat and name == "Revit Links":
                cat = doc.Settings.Categories.get_Item(DB.BuiltInCategory.OST_RvtLinks)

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
    links = (DB.FilteredElementCollector(doc, view.Id)
            .OfCategory(DB.BuiltInCategory.OST_RvtLinks)
            .WhereElementIsNotElementType()
            .ToElements())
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
    ids = (DB.FilteredElementCollector(doc)
            .OfCategory(DB.BuiltInCategory.OST_RvtLinks)
            .WhereElementIsNotElementType()
            .ToElementIds())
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
    ids = (DB.FilteredElementCollector(doc)
            .OfCategory(DB.BuiltInCategory.OST_RvtLinks)
            .WhereElementIsNotElementType()
            .ToElementIds())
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
    collector = (DB.FilteredElementCollector(doc)
                .OfCategory(DB.BuiltInCategory.OST_RvtLinks)
                .WhereElementIsNotElementType())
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
        cnt = (DB.FilteredElementCollector(doc, view.Id)
                .OfCategory(cat.Id)
                .WhereElementIsNotElementType()
                .GetElementCount())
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
    for link in (DB.FilteredElementCollector(revit.doc, revit.doc.ActiveView.Id)
                .OfCategory(DB.BuiltInCategory.OST_RvtLinks)
                .WhereElementIsNotElementType()):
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
        for link in (DB.FilteredElementCollector(revit.doc, revit.doc.ActiveView.Id)
                .OfCategory(DB.BuiltInCategory.OST_RvtLinks)
                .WhereElementIsNotElementType()):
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
