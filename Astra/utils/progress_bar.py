import sys
import time
from pystyle import Colors, Colorate

def show_progress(message="Обработка", duration=2):
    chars = "|/-\\"
    end_time = time.time() + duration
    i = 0
    while time.time() < end_time:
        char = chars[i % len(chars)]
        progress_text = f"{message} {char}"
        sys.stdout.write(f"\r{Colorate.Horizontal(Colors.purple_to_blue, progress_text)}")
        sys.stdout.flush()
        time.sleep(0.1)
        i += 1
    sys.stdout.write("\r" + " " * (len(message) + 2) + "\r")
    sys.stdout.flush()

def show_progress_steps(steps, delay=0.3):
    for i, step in enumerate(steps):
        progress_text = f"[{i+1}/{len(steps)}] {step}"
        print(Colorate.Horizontal(Colors.blue_to_purple, progress_text))
        time.sleep(delay)


