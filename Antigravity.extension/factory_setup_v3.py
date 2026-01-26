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
