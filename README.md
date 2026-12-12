# Drugs-Are-Not-Cool-Graphical-Edition
# Drugs Are Not Cool

**Build the empire. Learn why you shouldn't.**

A satirical drug-dealer management sim: grow, deal, hire workers and dodge police raids as your operation grows. The bigger you get, the closer they are. Crime doesn't pay.

By **Don'tDoDrugs.com** | Developers: Wahbi Bakbak, Younes Alaska

---

## About

You start with a borrowed garage and a little cash. Buy supplies, produce stock, answer customer emails, work the streets and expand your operation. Every sale raises your heat. Hit 100% and the police raid your base, take your cash and send you to jail.

The game is satire with a message: the more successful you get, the more it costs you. Drugs are not cool.

## Features

- Graphical interface with animated buttons, bars, floating cash and level-up effects
- Menu bar (File / Game / Help), breadcrumb navigation and number-key shortcuts
- Three drugs that unlock as you level up: Weed, Meth and Cocaine
- Customer emails with price haggling, street deals in three territories and a black market
- Workers, upgrades, stations, recipes and objectives
- Jail system with training, reputation building and a lawyer
- Easy, Normal and Hard difficulty
- Multiple save slots with autosave every night

## Requirements

- Python 3.8 or newer
- tkinter (included with the standard Windows and macOS installers)
  - Linux: `sudo apt install python3-tk`

No other packages are needed.

## Run

Keep `drugs_are_not_cool_gui.py` and `icon.ico` in the same folder, then:

```bash
python drugs_are_not_cool_gui.py
```

Saves are written to a `saves/` folder next to where you launch the game.

## Controls

| Input | Action |
|-------|--------|
| Mouse | Click any button or tile |
| `1` - `9` | Activate the button with that number badge |
| `Esc` | Return to your base (or the main menu) |
| `Ctrl+S` | Save |
| `F1` | How to Play |

## How to play

**Loop:** buy seeds and growing solution, produce drugs at the Drug Station, sell them, then sleep to start a new day.

- **Computer:** read customer emails (send, haggle or skip) and shop at Drugzon for seeds and growing solution.
- **Drug Station:** turn seeds and solution into product. Max production per visit starts at 5.
- **City:** Street Deal, Supplier (once a day), Black Market (20 reputation to sell), Upgrades and Hire Worker ($200).
- **Sleep:** ends the day, lowers heat by 20, runs your workers and autosaves.

| Drug | Unlocks | Needs |
|------|---------|-------|
| Weed | Level 1 | Grow Room (owned) |
| Meth | Level 3 | Lab ($800 at the Black Market) |
| Cocaine | Level 5 | Grow Room + Cocaine Recipe ($300) |

| Difficulty | Starting cash | Prices | Heat gain |
|------------|---------------|--------|-----------|
| Easy | $150 | +8% | -15% |
| Normal | $100 | normal | normal |
| Hard | $80 | -5% | +20% |

## Build an .exe (Windows)

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --icon=icon.ico drugs_are_not_cool_gui.py
```

The executable appears in `dist/`.

## Files

| File | Purpose |
|------|---------|
| `drugs_are_not_cool_gui.py` | The game |
| `icon.ico` | Window and taskbar icon |
| `icon_630x500.png` | Cover image for the store page |
| `saves/` | Save files (created automatically) |

## Notes

- Saves from the old text version are not compatible.
- Cheat codes and the achievements screen from the text version are not in the graphical edition.

## Credits

All rights reserved to Don'tDoDrugs.com (DDD.com).
Developers: Wahbi Bakbak and Younes Alaska.
