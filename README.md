# PONG GAME

A playable retro Pong game styled to match the supplied blue-space reference screenshot.

## Features
- Solo vs. bot: Easy, Medium, and Hard
- Local two-player mode
- Chaos mode with extra balls
- Survival mode with an increasingly challenging bot
- Choose a winning score from 1 to 20 before every match
- Blue starfield/nebula court with the supplied neon frame, title, score panels, and center divider
- Solid-white paddles and ball
- Winner screen and rematch

## Controls
### Menus
- Up / Down: navigate game modes
- Enter: confirm
- Left / Right: change winning score
- Click the score slider: select a score from 1 to 20
- Up / Down in Solo settings: choose bot difficulty
- Escape: go back

### During a match
- Player 1: W / S
- Player 2 (local mode): Up / Down
- P: pause
- Escape: return to menu

## Run
```bash
python -m pip install -r requirements.txt
python main.py
```

The game scales its 16:9 view to fit the available desktop, including the 1024x768 VNC display.

## Project assets
- `assets/space-court-background.png`: cleaned gameplay background derived from the supplied reference image, with moving-game objects removed.
- `assets/reference-pong-game.png`: original supplied screenshot.
