// Fills the standard multiline "details" widget of the Music Style Selector node
// with BPM, key and instruments of the selected style, live on dropdown change.
// Using the built-in multiline widget keeps scrolling and resizing native
// (classic nodes and Nodes 2.0).
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const NODE_NAME = "MusicStyleSelector";
let stylesPromise = null;

function loadStyles() {
  if (!stylesPromise) {
    stylesPromise = api
      .fetchApi("/music_style_selector/styles")
      .then((r) => r.json())
      .catch((err) => {
        console.warn("[MusicStyleSelector] Could not load style details:", err);
        stylesPromise = null; // allow a retry on the next update
        return {};
      });
  }
  return stylesPromise;
}

function formatDetails(entry) {
  if (!entry || !entry.details || entry.details.length === 0) {
    return "No genre is added to the prompt.";
  }
  const [tempo, key, ...instruments] = entry.details;
  const lines = [entry.name];
  if (tempo) lines.push(`Tempo: ${tempo}`);
  if (key) lines.push(`Key: ${key}`);
  if (instruments.length) lines.push(`Instruments: ${instruments.join(" | ")}`);
  return lines.join("\n");
}

function makeReadOnly(widget) {
  if (widget.inputEl) widget.inputEl.readOnly = true; // classic nodes
  if (widget.options) widget.options.read_only = true; // newer frontends
}

app.registerExtension({
  name: "MusicStyleSelector.Details",

  async beforeRegisterNodeDef(nodeType, nodeData) {
    if (nodeData.name !== NODE_NAME) return;

    const refresh = async function () {
      const combo = this.widgets?.find((w) => w.name === "style");
      const details = this.widgets?.find((w) => w.name === "details");
      if (!combo || !details) return;
      const styles = await loadStyles();
      details.value = formatDetails(styles[combo.value]);
      makeReadOnly(details);
      this.graph?.setDirtyCanvas(true, true);
    };

    const onNodeCreated = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function () {
      const result = onNodeCreated ? onNodeCreated.apply(this, arguments) : undefined;

      const combo = this.widgets?.find((w) => w.name === "style");
      if (combo) {
        const originalCallback = combo.callback;
        const node = this;
        combo.callback = function () {
          const r = originalCallback ? originalCallback.apply(this, arguments) : undefined;
          refresh.call(node);
          return r;
        };
      }

      refresh.call(this);
      return result;
    };

    // Widget values are restored after creation when a workflow is loaded.
    const onConfigure = nodeType.prototype.onConfigure;
    nodeType.prototype.onConfigure = function () {
      const result = onConfigure ? onConfigure.apply(this, arguments) : undefined;
      refresh.call(this);
      return result;
    };
  },
});
