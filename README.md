# Saturday

One lazy Saturday in the early 2000s, on one street. A small, writing-first slice-of-life game in a
16-bit style, built in the browser.

**Play the latest build:** https://chrisnbrooks.github.io/Saturday/

**Design doc:** https://claude.ai/artifact/GRgKvVxsUTvPUVLgxNNaD1

## What's here

| Folder | What it holds |
| --- | --- |
| `index.html`, `src/` | The game: plain JavaScript modules and an HTML canvas, no build step |
| `data/rooms/` | One JSON file per room: walls and furniture you can't walk through, lights, window, things you can walk behind |
| `assets/` | PNG art: room layers and character sprite sheets |
| `content/ink/` | Dialogue and descriptions, written in ink |
| `tools/art/` | Python scripts that generate the art (rerun them to regenerate any asset) |

## Running it locally

ES modules need a local web server, so opening `index.html` directly won't work. From the repo folder:

```
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Regenerating art

```
pip install pillow
python3 tools/art/bedroom.py
python3 tools/art/player.py
```
