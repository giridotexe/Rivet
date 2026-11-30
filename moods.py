import time
from collections import deque
from senses import read_senses

FACES = {
    "starving": "(x_x)   feed me...",
    "dizzy":    "(@_@)   too many apps",
    "sweating": "(>_<;)  so hot",
    "hungry":   "(o_o)   snack soon?",
    "eating":   "(^o^)   nom nom",
    "happy":    "(^_^)   life is good",
}

MAX_APPS = 8   # this many open apps makes him dizzy

def decide_mood(senses, cpu_average):
    battery = senses["battery"]
    plugged = senses["plugged"]
    apps = senses.get("apps", 0)
    on_battery = battery is not None and not plugged

    # order matters: the most urgent mood wins
    if on_battery and battery <= 10:
        return "starving"
    if cpu_average >= 70:
        return "sweating"
    if apps >= MAX_APPS:
        return "dizzy"
    if on_battery and battery <= 30:
        return "hungry"
    if plugged and battery is not None and battery < 100:
        return "eating"
    return "happy"

if __name__ == "__main__":
    cpu_history = deque(maxlen=5)   # last 5 readings
    while True:
        senses = read_senses()
        cpu_history.append(senses["cpu"])
        average = sum(cpu_history) / len(cpu_history)
        mood = decide_mood(senses, average)
        print(f"{FACES[mood]}  | battery {senses['battery']}% | cpu {average:.0f}%")
        time.sleep(1)
