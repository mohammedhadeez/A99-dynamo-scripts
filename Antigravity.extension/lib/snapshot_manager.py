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
