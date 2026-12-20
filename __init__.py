"""Music Style Selector for ComfyUI.

Reads music_styles.txt (same folder) and offers every style in a native,
scrollable COMBO dropdown (labels look like "Rock: Hard rock").
A small frontend extension (web/music_style_selector.js) fills the standard
multiline "details" field of the node with the selected style (BPM, key,
instruments), live and without running the workflow. The field is display
only; its content is ignored when the node runs.

File format, one style per line:
    Category | Name | BPM | key tendency | core instruments

Outputs:
    genre_line - "<prefix><Name> | <BPM> | <key> | <instruments>\n", or "" for Auto
    genre_name - only the style name, or "" for Auto

Restart ComfyUI after editing music_styles.txt.
"""

import os

_DIR = os.path.dirname(os.path.abspath(__file__))
_STYLES_FILE = os.path.join(_DIR, "music_styles.txt")
AUTO = "Auto (let the model decide)"

WEB_DIRECTORY = "./web"


def _load_styles():
    """Return {combo label: {"name", "line", "details"}}; Auto always comes first."""
    styles = {AUTO: {"name": "", "line": "", "details": []}}
    try:
        with open(_STYLES_FILE, encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                parts = [p.strip() for p in line.split("|")]
                if len(parts) < 3:
                    continue
                category, name, details = parts[0], parts[1], parts[2:]
                label = f"{category}: {name}"
                styles[label] = {
                    "name": name,
                    "line": " | ".join([name] + details),
                    "details": details,
                }
    except OSError as err:
        print(f"[MusicStyleSelector] Could not read {_STYLES_FILE}: {err}")
    return styles


_STYLES = _load_styles()

# Expose the details to the frontend extension (read-only JSON endpoint).
try:
    from aiohttp import web
    from server import PromptServer

    @PromptServer.instance.routes.get("/music_style_selector/styles")
    async def _styles_route(request):
        payload = {
            label: {"name": s["name"], "details": s["details"]}
            for label, s in _STYLES.items()
        }
        return web.json_response(payload)

except Exception as err:  # running outside ComfyUI (e.g. tests)
    print(f"[MusicStyleSelector] Details endpoint not registered: {err}")


class MusicStyleSelector:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "style": (list(_STYLES.keys()),),
                "prefix": ("STRING", {"default": "Requested genre: "}),
            },
            "optional": {
                # Display only: filled by the frontend extension, ignored on execution.
                "details": (
                    "STRING",
                    {"multiline": True, "default": "", "dynamicPrompts": False},
                ),
            },
        }

    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("genre_line", "genre_name")
    FUNCTION = "select"
    CATEGORY = "utils/text"

    def select(self, style, prefix, details=""):
        entry = _STYLES.get(style)
        if not entry or not entry["line"]:  # Auto or unknown entry: add nothing
            return ("", "")
        return (f"{prefix}{entry['line']}\n", entry["name"])


NODE_CLASS_MAPPINGS = {"MusicStyleSelector": MusicStyleSelector}
NODE_DISPLAY_NAME_MAPPINGS = {"MusicStyleSelector": "Music Style Selector"}
__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
