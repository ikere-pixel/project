# Starstrike — Galactic Pong

Starstrike is a single-player, space-themed Pong game built with Python and
Pygame Community Edition. Defend the left side of the arena, return the energy
ball past the AI, and be the first to score 7 points.

## Run locally

Requires Python 3.10 or newer. Install the project and run it with:

```bash
python -m pip install -e .
python -m starstrike
```

## Build for the web

Pygbag packages the game for WebAssembly. Install the optional web tools and
build from the repository root:

```bash
python -m pip install -e ".[web]"
python -m pygbag --build .
```

The static site is generated in `build/web/`. Deploy the contents of that
directory together to a static web host. The generated page also loads the
Pygbag WebAssembly runtime from its CDN.

### Test the Codespaces web preview

To check the forwarded port and Pygbag runtime independently of the game, start
the minimal Hello World app:

```bash
python -m pygbag --port 8001 --cdn https://pygame-web.github.io/cdn/0.9.3/ web-smoke-test
```

Keep that terminal running and open the forwarded port 8001 URL in your browser.
When the Hello World appears, stop the server with **Ctrl+C**. To preview the
actual game instead, run
`python -m pygbag --port 8001 --cdn https://pygame-web.github.io/cdn/0.9.3/ .`.

For static deployment of the smoke test, build it with
`python -m pygbag --build web-smoke-test`; deploy every file in
`web-smoke-test/build/web/`, not just `index.html`.

## Controls

- **W / S** or **Up / Down**: move your paddle
- **Space**: start a match or play again
- **R**: return to the title screen after a match
- **Escape**: quit

The ball serves automatically after each point. Returns closer to the edge of
your paddle send the ball at a sharper angle, and each return slightly increases
its speed. The AI tracks the ball and gets faster as your score increases.

## Project layout

- `main.py`: browser entry point used by Pygbag
- `starstrike/game.py`: game states, input, AI, scoring, and drawing
- `starstrike/entities.py`: paddle and ball movement and collisions
- `starstrike/constants.py`: screen dimensions, colors, and tuning values
- `tests/`: focused tests for game entity behavior

Run the tests with:

```bash
python -m unittest discover -s tests
```
