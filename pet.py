import math
import threading
import time
import tkinter as tk
from collections import deque

from moods import decide_mood
from senses import read_senses

SIZE = 220
SCALE = 0.5         # whole pet: 1.0 is full size, smaller number = smaller dog
TONGUE_SIZE = 1.0   # tongue only: try 0.7 for a shorter, thinner tongue
TRICK_SECONDS = 1.2  # how long the jump and spin lasts
JUMP_HEIGHT = 38
SPINS = 2
CLEAR = "#ff00fe"  # this colour becomes see-through on Windows
INK = "#222233"

MOODS = ["happy", "eating", "hungry", "starving", "sweating", "dizzy"]

# metal shades, dark to light
DARK, MID, LIGHT, SHINE = "#4b5064", "#858ca3", "#b9c0d4", "#eef1fa"
# eye glow per mood: outer, middle, inner, core
GLOW = ["#4a1d7a", "#7b2fd0", "#b366ff", "#f1dcff"]
EYES = {
    "starving": ["#2c2140", "#3d2b5c", "#55397d", "#7d62a6"],  # nearly out
    "hungry":   ["#38205c", "#5b2f96", "#8650c4", "#cdb0ee"],  # dim
    "sweating": ["#7a1d6c", "#c02fae", "#ff66dd", "#ffe0f7"],  # overheating
}

current_mood = "happy"
forced_mood = None  # set from the right-click menu for testing
trick_start = 0.0   # when he was last tapped


def watch_laptop():
    """Runs in the background so reading stats never freezes the animation."""
    global current_mood
    history = deque(maxlen=5)
    while True:
        senses = read_senses()  # takes about 1 second
        history.append(senses["cpu"])
        current_mood = decide_mood(senses, sum(history) / len(history))
        time.sleep(0.5)


def oval(x, y, rx, ry, fill, outline="", width=1):
    canvas.create_oval(x - rx, y - ry, x + rx, y + ry,
                       fill=fill, outline=outline, width=width)


def line(*points, width=4, fill=INK):
    canvas.create_line(*points, width=width, fill=fill,
                       capstyle="round", smooth=True)


def plate(points, fill, smooth=True, width=3):
    canvas.create_polygon(*points, fill=fill, outline=INK, width=width, smooth=smooth)


def rivet(x, y):
    oval(x, y, 3, 3, LIGHT, INK, 1)


def leg(x, top, bottom):
    line(x, top, x, bottom, width=15)
    line(x, top, x, bottom, width=10, fill=MID)
    line(x - 2, top, x - 2, bottom, width=3, fill=LIGHT)
    oval(x - 5, bottom + 2, 12, 7, DARK, INK, 3)  # paw, toes point left


def draw_tail(x, y, mood, t):
    speed = {"trick": 20, "happy": 12, "eating": 9, "hungry": 3, "dizzy": 2}.get(mood, 0)
    wag = math.sin(t * speed) * 10
    end_x, end_y = x + 24 + wag, y - 28
    if mood == "starving":
        end_x, end_y = x + 32, y + 10
    elif mood == "sweating":
        end_x, end_y = x + 30, y - 6
    points = (x, y, x + 22, y - 6, end_x, end_y)
    line(*points, width=10)
    line(*points, width=5, fill=LIGHT)
    oval(end_x, end_y, 6, 6, EYES.get(mood, GLOW)[2], INK, 2)


def draw_eye(x, y, mood, t):
    colors = EYES.get(mood, GLOW)
    pulse = math.sin(t * (10 if mood == "sweating" else 3))
    oval(x, y, 23, 23, DARK, INK, 3)  # socket
    if mood not in ("starving", "dizzy", "trick") and t % 3.5 < 0.15:  # blink
        line(x - 15, y, x + 15, y, width=5, fill=colors[2])
        return
    if mood == "starving" and t % 1.6 < 0.2:  # power flicker
        return
    for radius, color in zip((19 + pulse * 1.5, 15 + pulse, 10, 4), colors):
        oval(x, y, radius, radius, color)
    if mood == "dizzy":
        points = []
        for i in range(34):
            angle = i * 0.5 - t * 9
            points += [x + i * 0.5 * math.cos(angle), y + i * 0.5 * math.sin(angle)]
        line(*points, width=2, fill=colors[3])
    elif mood in ("eating", "trick"):  # happy ^ eye
        line(x - 11, y + 5, x, y - 7, x + 11, y + 5, width=5, fill=colors[3])
    else:
        oval(x + 7, y - 7, 3, 3, "white")


def draw_tongue(x, y, t):
    w = 6 * TONGUE_SIZE
    length = (14 + math.sin(t * 12) * 3) * TONGUE_SIZE  # panting
    plate((x - w, y, x + w, y, x + w, y + length * 0.6, x + w * 0.7, y + length,
           x - w * 0.7, y + length, x - w, y + length * 0.6), "#d56bff", False, 2)
    line(x, y + 2, x, y + length * 0.65, width=1)
    # redraw the lip so the tongue tucks under it
    line(x - 9, y - 2, x - 4, y + 2, x, y - 3, x + 4, y + 2, x + 9, y - 2, width=2)


def shrink():
    """Resize everything that was just drawn."""
    canvas.scale("all", 0, 0, SCALE, SCALE)
    for item in canvas.find_all():
        if canvas.type(item) == "text":
            size = 18 if canvas.itemcget(item, "text") == "\u2605" else 11
            canvas.itemconfig(item, font=("Segoe UI", max(6, round(size * SCALE)), "bold"))
        else:
            width = float(canvas.itemcget(item, "width"))
            canvas.itemconfig(item, width=width * SCALE)


def draw_dog(cx, cy, head_dx, head_dy, mood, t):
    """cx, cy is the middle of the body. The head sits to the left of it."""
    lying = mood == "starving"
    draw_tail(cx + 48, cy - 8, mood, t)

    if not lying:
        for offset in (-22, 40):  # far legs
            leg(cx + offset, cy + 8, 188)

    # body
    plate((cx - 42, cy - 26, cx + 10, cy - 32, cx + 52, cy - 22, cx + 58, cy + 8,
           cx + 40, cy + 26, cx - 10, cy + 28, cx - 44, cy + 18, cx - 52, cy - 6), MID)
    line(cx - 28, cy - 20, cx + 8, cy - 24, cx + 40, cy - 17, width=5, fill=SHINE)
    line(cx + 14, cy - 26, cx + 20, cy, cx + 12, cy + 24, width=2)  # panel seam
    for dx, dy in ((30, -8), (36, 11), (-2, 16)):
        rivet(cx + dx, cy + dy)

    if lying:
        for offset in (-44, 14):  # paws stretched out to the left
            oval(cx + offset, 188, 20, 8, DARK, INK, 3)
    else:
        for offset in (-38, 24):  # near legs
            leg(cx + offset, cy + 12, 192)

    hx, hy = cx - 34 + head_dx, cy - 42 + head_dy
    droop = {"hungry": 14, "starving": 28, "sweating": 10}.get(mood, 0)
    twitch = math.sin(t * 7) * 3 if mood in ("happy", "eating", "trick") else 0

    for side in (-1, 1):  # ears
        tip_x = hx + side * (42 + droop * 0.5) + twitch
        tip_y = hy - 50 + droop * 1.6
        plate((hx + side * 14, hy - 28, tip_x, tip_y, hx + side * 40, hy - 10), DARK, False)
        line(hx + side * 22, hy - 25, tip_x - side * 4, tip_y + 7,
             width=4, fill=EYES.get(mood, GLOW)[2])

    # collar, then head
    line(hx - 22, hy + 36, hx, hy + 42, hx + 26, hy + 33, width=9, fill=GLOW[1])
    plate((hx - 40, hy - 24, hx, hy - 38, hx + 40, hy - 24, hx + 44, hy + 14,
           hx + 20, hy + 36, hx - 20, hy + 36, hx - 44, hy + 14), LIGHT)
    line(hx - 28, hy - 22, hx - 4, hy - 30, hx + 14, hy - 28, width=5, fill=SHINE)
    rivet(hx - 33, hy + 8)
    rivet(hx + 33, hy + 8)

    draw_eye(hx, hy - 7, mood, t)

    # snout, nose and mouth
    my = hy + 24
    if mood == "eating":
        oval(hx, my + 12, 9, 3 + 6 * abs(math.sin(t * 9)), INK)
    oval(hx, my, 19, 13, MID, INK, 3)
    oval(hx, my - 5, 7, 5, INK)
    oval(hx - 2, my - 7, 2, 1, SHINE)
    if mood == "trick":  # big open smile
        plate((hx - 13, my + 3, hx, my + 6, hx + 13, my + 3, hx + 8, my + 16,
               hx, my + 20, hx - 8, my + 16), INK, width=2)
        oval(hx, my + 14, 6, 4, "#d56bff")
    elif mood in ("hungry", "starving", "dizzy"):
        line(hx - 9, my + 7, hx - 4, my + 4, hx, my + 7, hx + 4, my + 4, hx + 9, my + 7, width=2)
    else:
        line(hx - 9, my + 4, hx - 4, my + 8, hx, my + 3, hx + 4, my + 8, hx + 9, my + 4, width=2)
    if mood == "sweating":
        draw_tongue(hx, my + 6, t)  # starts right at the mouth line
    return hx, hy


def animate():
    t = time.time()
    mood = forced_mood or current_mood
    canvas.delete("all")
    progress = (t - trick_start) / TRICK_SECONDS  # 0 to 1 while tapped
    doing_trick = 0 <= progress < 1
    if doing_trick:
        mood = "trick"

    cx, cy, head_dx, head_dy = 125, 148, 0, 0
    bounce = math.sin(t * 3)

    if mood == "trick":
        cy -= math.sin(math.pi * progress) * JUMP_HEIGHT  # up, then down
    elif mood == "happy":
        cy -= abs(bounce) * 10
    elif mood == "eating":
        head_dy = bounce * 3
    elif mood == "hungry":
        head_dy = 8 + bounce * 2
    elif mood == "starving":
        cy, head_dy = 166, 24 + bounce  # lying down, chin on the floor
    elif mood == "sweating":
        cx += math.sin(t * 25) * 1.5
        head_dy = 4 + math.sin(t * 12) * 2
    elif mood == "dizzy":
        head_dx = math.sin(t * 4) * 8
        head_dy = math.cos(t * 4) * 4

    hx, hy = draw_dog(cx, cy, head_dx, head_dy, mood, t)

    if mood == "sweating":
        for offset, side in ((0, -1), (0.5, 1)):
            fall = (t + offset) % 1
            x, y = hx + side * 56, hy - 20 + fall * 50
            plate((x, y - 12, x - 7, y, x, y + 7, x + 7, y), "#58b7ff", width=2)
    elif mood == "dizzy":
        for i in range(3):
            angle = t * 5 + i * 2.1
            canvas.create_text(hx + 48 * math.cos(angle), hy - 48 + 12 * math.sin(angle),
                               text="\u2605", fill="#c58bff", font=("Segoe UI", 18))
    elif mood == "eating":
        fall = t % 1
        x, y = 15 + fall * (hx - 15), hy - 20 + fall * 55
        plate((x, y - 14, x - 9, y + 2, x - 1, y + 2, x - 4, y + 14, x + 9, y - 3,
               x + 1, y - 3), "#ffd600", False, 1)
    elif mood in ("hungry", "starving"):
        text = "snack?" if mood == "hungry" else "low power..."
        canvas.create_rectangle(105, 22, 205, 50, fill="white", outline=INK, width=2)
        canvas.create_text(155, 36, text=text, fill=INK, font=("Segoe UI", 11, "bold"))

    if doing_trick:
        # squash and mirror him sideways so he looks like he's turning around
        turn = math.cos(progress * SPINS * 2 * math.pi)
        if abs(turn) < 0.08:
            turn = 0.08
        canvas.scale("all", 105, 0, turn, 1)

    shrink()
    root.after(33, animate)  # about 30 frames per second


def start_drag(event):
    root.drag = (event.x, event.y)
    root.press = (event.x_root, event.y_root)


def drag(event):
    x = event.x_root - root.drag[0]
    y = event.y_root - root.drag[1]
    root.geometry(f"+{x}+{y}")


def release(event):
    """A tap is a click where the mouse barely moved (otherwise it's a drag)."""
    global trick_start
    moved = abs(event.x_root - root.press[0]) + abs(event.y_root - root.press[1])
    mood = forced_mood or current_mood
    busy = time.time() - trick_start < TRICK_SECONDS
    if moved < 6 and mood in ("happy", "eating") and not busy:
        trick_start = time.time()


def force(mood):
    global forced_mood
    forced_mood = mood


root = tk.Tk()
root.overrideredirect(True)          # no title bar
root.attributes("-topmost", True)    # stay above other windows
window = round(SIZE * SCALE)
x = root.winfo_screenwidth() - window - 40
y = root.winfo_screenheight() - window - 80
root.geometry(f"{window}x{window}+{x}+{y}")

canvas = tk.Canvas(root, width=window, height=window, bg=CLEAR, highlightthickness=0)
canvas.pack()
try:
    root.attributes("-transparentcolor", CLEAR)
except tk.TclError:
    pass  # only supported on Windows

menu = tk.Menu(root, tearoff=0)
menu.add_command(label="Auto (follow laptop)", command=lambda: force(None))
for name in MOODS:
    menu.add_command(label=f"Preview: {name}", command=lambda m=name: force(m))
menu.add_separator()
menu.add_command(label="Quit", command=root.destroy)

canvas.bind("<Button-1>", start_drag)
canvas.bind("<B1-Motion>", drag)
canvas.bind("<ButtonRelease-1>", release)
canvas.bind("<Button-3>", lambda e: menu.tk_popup(e.x_root, e.y_root))

threading.Thread(target=watch_laptop, daemon=True).start()
animate()
root.mainloop()
