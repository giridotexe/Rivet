# Rivet

A one-eyed robot desktop pet whose mood follows your laptop. He eats when you charge, droops when the battery runs low and sweats when your CPU is working hard.

![The six moods of the robo-pup](preview.png)

## Features

- Animated metal dog drawn entirely in code (no sprite files)
- Moods driven by live battery, CPU and open-app readings
- Transparent, always-on-top window you can drag anywhere
- Tap him while he's happy or eating and he jumps and spins
- Right-click menu to preview any mood or quit

## Moods

Checked from top to bottom; the first match wins.

| Mood | Trigger | Behaviour |
|---|---|---|
| Starving | On battery, 10% or less | Lies down, eye flickers |
| Sweating | Average CPU 70% or more | Eye turns pink, tongue out |
| Dizzy | 8 or more open apps | Spiral eye, stars |
| Hungry | On battery, 30% or less | Ears droop, asks for a snack |
| Eating | Plugged in, below 100% | Eats lightning |
| Happy | Everything else | Hops and wags |

## Requirements

- Windows (the transparent background is Windows-only)
- Python 3 from [python.org](https://www.python.org/downloads/windows/), with Tkinter included
- [psutil](https://pypi.org/project/psutil/)

> Avoid Python builds bundled with other apps (such as Inkscape). Installing `psutil` can fail on them.

## Installation

```powershell
git clone https://github.com/<your-username>/Rivet.git
cd Rivet
py -3 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install psutil
```

## Usage

```powershell
python pet.py
```

| Action | Result |
|---|---|
| Left-click and drag | Move him |
| Tap | Jump and spin (happy or eating only) |
| Right-click | Preview moods, return to auto, or quit |

## Run without a terminal

From the `Rivet` folder, this creates desktop and startup shortcuts with the robo-pup icon:

```powershell
$dir = (Get-Location).Path
$shell = New-Object -ComObject WScript.Shell

foreach ($place in "Desktop", "Startup") {
    $folder = [Environment]::GetFolderPath($place)
    $link = $shell.CreateShortcut("$folder\RoboPup.lnk")
    $link.TargetPath = "$dir\venv\Scripts\pythonw.exe"
    $link.Arguments = "`"$dir\pet.py`""
    $link.WorkingDirectory = $dir
    $link.IconLocation = "$dir\robopup.ico,0"
    $link.Save()
}
```

If you move the folder, run it again. To stop auto-start, press `Win + R`, enter `shell:startup` and delete `RoboPup`.

## Configuration

Edit the constants at the top of `pet.py`:

| Setting | Default | Controls |
|---|---|---|
| `SCALE` | `0.7` | Size of the dog |
| `TONGUE_SIZE` | `1.0` | Size of the tongue |
| `TRICK_SECONDS` | `1.2` | Length of the jump and spin |
| `JUMP_HEIGHT` | `38` | How high he jumps |
| `SPINS` | `2` | Number of spins |

Mood thresholds live in `moods.py` (`MAX_APPS` and `decide_mood()`).

## Project structure

```
Rivet/
├── pet.py         # window, drawing and animation
├── moods.py       # turns readings into a mood
├── senses.py      # reads battery, CPU, temperature and open apps
├── robopup.ico    # shortcut icon
├── preview.png    # README image
└── README.md
```

## Troubleshooting

- **Nothing appears from the shortcut:** run `.\venv\Scripts\python.exe pet.py` to see the error.
- **`No module named 'moods'`:** make sure the file is named `moods.py` and sits next to `pet.py`.
- **PowerShell blocks activation:** run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.
- **Temperature shows `None`:** expected on Windows; sweating uses CPU usage instead.

## Roadmap

- [ ] Browser extension to count individual browser tabs