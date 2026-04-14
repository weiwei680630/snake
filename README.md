# Snake Game

A classic Snake game served over localhost with these features:
- **2 regular foods** always on the board (red squares, +10 pts each)
- **1 super food** always on the board (yellow circle, +30 pts, grows snake by 2)
- **Pause / Resume** with `Space`
- **Wall wrap-around** — snake passes through walls and appears on the opposite side

## Prerequisites

- Python 3 installed

## Start the server

```bash
python server.py
```

Then open your browser at **http://localhost:3000**

## Controls

| Key | Action |
|-----|--------|
| Arrow Keys | Move the snake |
| Space | Pause / Resume |
| R | Restart game |

## Food types

| Food | Shape | Points | Effect |
|------|-------|--------|--------|
| Regular food | Red square | +10 | Grow snake by 1 |
| Super food | Yellow circle | +30 | Grow snake by 2 |

## Stop the server

Press `Ctrl + C` in the terminal.
