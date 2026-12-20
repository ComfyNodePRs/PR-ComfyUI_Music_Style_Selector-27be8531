# Music Style Selector for ComfyUI

A small ComfyUI custom node that lets you pick a music style from a long, categorized list in a normal dropdown, and shows its typical tempo, key and core instruments right inside the node. The selected style is output as a ready-to-use text line, for example to feed a music prompt, an LLM prompt enhancer or a music generation model.

```
Requested genre: Uplifting trance | 132-140 BPM | minor | supersaws, piano, euphoric breakdown, pads, driving kick
```

## Features

- **224 music styles in 14 categories**, shown as `Category: Style` (e.g. `Rock: Hard rock`, `Electronic: Uplifting trance`).
- **Native scrollable dropdown.** The node does not grow with the number of entries, unlike a "Custom Combo" node with one field per option.
- **Live details.** The `details` field shows tempo, key tendency and core instruments of the selected style as soon as you change the dropdown, without running the workflow.
- **Auto entry.** `Auto (let the model decide)` outputs an empty string, so nothing is added to your prompt.
- **Editable list.** All styles live in a plain text file (`music_styles.txt`); add, change or remove lines as you like.
- No extra Python dependencies.

## Installation

Clone the repository into your `custom_nodes` folder:

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/VRAM-Hoarder/ComfyUI_Music_Style_Selector.git
```

Or download the repository as ZIP from GitHub and extract it into `ComfyUI/custom_nodes/`.

Then restart ComfyUI and reload the browser page (Ctrl+F5). The node appears as **Music Style Selector** in the category `utils/text` (you can also find it via node search).

The folder should look like this:

```
custom_nodes/ComfyUI_Music_Style_Selector/
├── __init__.py
├── music_styles.txt
├── LICENSE
├── README.md
└── web/
    └── music_style_selector.js
```

## The node

| Widget / output | Description |
|---|---|
| `style` | Dropdown with all styles, sorted by category. `Auto (let the model decide)` is the first entry. |
| `prefix` | Text placed in front of the style line. Default: `Requested genre: ` |
| `details` | Display only. Filled automatically with tempo, key and instruments of the selected style. Its content is ignored when the node runs. |
| `genre_line` (output) | `<prefix><Name> \| <BPM> \| <key> \| <instruments>` followed by a line break. Empty string for `Auto`. |
| `genre_name` (output) | Only the style name, e.g. `Uplifting trance`. Empty string for `Auto`. |

<img width="1249" height="572" alt="grafik" src="https://github.com/user-attachments/assets/cea91d08-1f76-4e15-980b-de28e9e93a62" />
<img width="935" height="504" alt="grafik" src="https://github.com/user-attachments/assets/5b2da438-7725-4faa-bb9e-350469d51fb3" />

### Typical use

Append `genre_line` to your prompt with a string concatenate node. A simple example is an LLM-based prompt enhancer for music generation:

```
[system prompt] + [song length line] + [genre_line] + [user idea]
```

Because `genre_line` ends with a line break and is empty for `Auto`, it can be chained without extra handling. If you use an LLM to expand the idea, you can add a rule like this to its system prompt:

```
- The user prompt may contain a line "Requested genre: <name> | <tempo> | <key tendency> | <core instruments>". If present, use <name> as the main genre of the song. Pick the tempo and key inside the given tendencies and build the instrumentation around the listed core instruments, adding other fitting instruments and creative detail. The user's own text has priority if it contradicts the genre line.
```

## Included styles

The list covers these categories (number of styles in brackets):

Pop (20), Rock (28), Metal (12), Electronic (49), Hip Hop (11), R&B & Soul (9), Jazz (13), Blues (4), Folk & Country (17), Classical & Score (21), Easy Listening (2), Latin & World (26), Ambient & New Age (7), Seasonal & Occasion (5).

The tempo, key and instrument values are rough, typical tendencies meant as a starting point. They are not strict rules. For styles with half-time feel (e.g. trap, drill, phonk) the BPM range is given as the felt tempo of the hi-hat grid.

## Customizing the list

Edit `music_styles.txt`. One style per line:

```
Category | Name | BPM | key tendency | core instruments
```

Example:

```
Electronic | Uplifting trance | 132-140 BPM | minor | supersaws, piano, euphoric breakdown, pads, driving kick
```

- Empty lines and lines starting with `#` are ignored.
- The dropdown label is built as `Category: Name`; the order in the file is the order in the dropdown.
- Instruments may be a comma separated list. Do not use `|` inside a field.
- **Restart ComfyUI** after editing; the file is read once at startup.

## How the live details work

The Python part serves the style details as JSON at `/music_style_selector/styles`. A small frontend extension (`web/music_style_selector.js`) fetches them once and writes the text of the selected style into the standard multiline `details` widget whenever the dropdown changes or a workflow is loaded. Because it uses the built-in multiline widget, scrolling and resizing behave like in any other text node.

## Known issues

- **Nodes 2.0 (Vue nodes, beta):** In the new renderer, output sockets can be drawn at the bottom of a node while links attach at the top. This also happens with core nodes such as *Load Image* and is not specific to this node. The classic node renderer is unaffected and is the one this node was tested with.
- The `details` field may be editable in some frontends. Editing it has no effect; it is overwritten on the next selection.

## Requirements

- ComfyUI with a frontend that loads extensions from `WEB_DIRECTORY` (any current version).
- No additional Python packages.

## License

This project is licensed under the [MIT License](LICENSE).
