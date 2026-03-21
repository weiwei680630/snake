# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the Game

```bash
python server.py
```

Then open `http://localhost:3000` in a browser. No build step required.

## Architecture

Single-page snake game with a minimal Python static file server.

- [server.py](server.py) — Python 3 `http.server`-based static server on port 3000, no dependencies
- [index.html](index.html) — All game logic, rendering, and styling in one self-contained file

### Game Loop

Uses `requestAnimationFrame` with a 120ms accumulator-based tick. Game states: `idle → running → paused / dead`.

### Core Systems (all in `index.html`)

- **Grid:** 25×25 cells on a 500×500 canvas
- **Snake:** Array of `{x, y}` segments; head at index 0
- **Food:** 2 regular (red, +10 pts, +1 length) + 1 super food (yellow circle, +30 pts, +2 length); respawns avoiding occupied cells
- **Physics:** Toroidal wrap-around on all edges; self-collision ends the game
- **Input:** Arrow keys (direction, with reverse-prevention), Space (pause/resume), R (restart)
- **High score:** Session-only (not persisted to storage)