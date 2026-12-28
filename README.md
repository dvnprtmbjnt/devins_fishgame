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

## How to Run
Open your Command Prompt, tne enter these commands:
pip install pygame
python catch_fish_game/catch_fish_game.py

Note: You can skip the first command if you already have pygame installed in your computer.

## Gameplay Preview
<img width="597" height="470" alt="Screenshot 2026-12-28 233024" src="https://github.com/user-attachments/assets/57e551d0-8be5-4b74-a5fb-b46d6427c108" />
<img width="584" height="472" alt="Screenshot 2026-12-28 233504" src="https://github.com/user-attachments/assets/e0dcecbf-38a4-4c3c-a5ca-fefc65e64522" />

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

