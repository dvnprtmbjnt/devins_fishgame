# devins_fishgame
🌊 🐠First GitHub project: an aquarium-themed Pygame catcher featuring character selection, auto-generated PNG assets, neon outline glow, balanced HP recovery, and milestone speed scaling.

# Catch the Falling Object (Aquarium Edition)

A 2D Pygame arcade game where you control an aquarium fish to catch falling pellets, keep your HP bar alive, and survive escalating speed.

## Gameplay Mechanics
- **Character Selection:** Pick 1 of 3 fish sprites (`ikan_1.png`–`ikan_3.png`) on the start screen before starting a run.
- **Controls:** Move left and right using `A` / `D` or `Left` / `Right` arrow keys.
- **Scoring & HP Balance:** Catching dark-red pellets increases your score and gradually restores HP; missing pellets reduces HP until it reaches `0` (Game Over).
- **Speed Scaling:** Pellet fall speed increases every **100 points**.
- **Assets & Window:** Runs in a 4:3 aquarium view (`bg_akuarium.png`) with neon-outline glow on the player fish and automatic horizontal flipping when turning left.

## Project Structure
```text
.
├── README.md
└── catch_fish_game/
    ├── catch_fish_game.py
    ├── bg_akuarium.png
    ├── ikan_1.png
    ├── ikan_2.png
    └── ikan_3.png
