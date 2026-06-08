"""
Dream League Soccer - Auto Bot
Ishlatish:
    pip install pyautogui opencv-python keyboard Pillow numpy
    python game_bot.py
S = Start / Stop | Ctrl+C = Chiqish
"""

import os, sys, time, threading
import cv2, numpy as np, pyautogui, keyboard
from PIL import ImageGrab

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
BUTTONS_DIR = os.path.join(BASE_DIR, "buttons")

CONFIDENCE    = 0.78
SCAN_INTERVAL = 0.4
COOLDOWN      = 5.0

# Har bir tugma bosilgandan keyin qancha kutish (sekund)
WAIT_AFTER = {
    "karera":        3.0,   # Karyer menyu yuklanishini kut
    "igrat_seychas": 3.0,   # Match sahifasi yuklanishini kut
    "igrat":         5.0,   # Match yuklanishini kut (uzoqroq)
    "vozobnovit":    2.0,
    "prodolzit":     2.0,
}

BUTTON_FILES = {
    "karera":        "karera.png",
    "igrat_seychas": "igrat_seychas.png",
    "igrat":         "igrat.png",
    "vozobnovit":    "vozobnovit.png",
    "prodolzit":     "prodolzit.png",
}

CHECK_ORDER = ["karera", "igrat_seychas", "igrat", "vozobnovit", "prodolzit"]

stop_event = threading.Event()
running    = False
bot_thread = None


def load_templates():
    templates = {}
    for name, filename in BUTTON_FILES.items():
        path = os.path.join(BUTTONS_DIR, filename)
        if not os.path.isfile(path):
            print(f"  [!] Topilmadi: {path}")
            continue
        img = cv2.imread(path, cv2.IMREAD_COLOR)
        if img is not None:
            templates[name] = img
            print(f"  [✔] Yuklandi: {filename}")
    return templates


def take_screenshot():
    screen = ImageGrab.grab()
    return cv2.cvtColor(np.array(screen), cv2.COLOR_RGB2BGR)


def find_button(screen_bgr, template_bgr):
    result = cv2.matchTemplate(screen_bgr, template_bgr, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(result)
    if max_val >= CONFIDENCE:
        h, w = template_bgr.shape[:2]
        return max_loc[0] + w // 2, max_loc[1] + h // 2, max_val
    return None


def click_at(x, y, name):
    pyautogui.moveTo(x, y, duration=0.2)
    pyautogui.click()
    wait = WAIT_AFTER.get(name, 1.5)
    print(f"  [✔] Bosildi: {name:20s} → ({x}, {y}) | {wait}s kutilmoqda...")
    time.sleep(wait)


def bot_loop():
    global running
    templates = load_templates()
    if not templates:
        print("[XATO] Rasmlar yuklanmadi!")
        running = False
        return

    last_click_time = {name: 0.0 for name in BUTTON_FILES}
    karera_done = False
    sikl = 0

    print("\n" + "═"*52)
    print("  BOT ISHGA TUSHDI")
    print("═"*52 + "\n")

    while not stop_event.is_set():
        try:
            screen = take_screenshot()
        except Exception as e:
            print(f"[XATO] {e}")
            time.sleep(1)
            continue

        now = time.time()
        clicked = False

        for name in CHECK_ORDER:
            if name == "karera" and karera_done:
                continue
            if (now - last_click_time[name]) < COOLDOWN:
                continue
            template = templates.get(name)
            if template is None:
                continue

            found = find_button(screen, template)
            if found:
                cx, cy, score = found
                print(f"  [👁] {name:20s} aniqlik:{score:.2f}")
                click_at(cx, cy, name)
                last_click_time[name] = time.time()

                if name == "karera":
                    karera_done = True
                    sikl += 1
                    print(f"\n  ── Sikl #{sikl} ──\n")

                clicked = True
                break

        if not clicked:
            time.sleep(SCAN_INTERVAL)

    print("\n[BOT] To'xtatildi.\n")
    running = False


def toggle():
    global running, bot_thread, stop_event
    if not running:
        running = True
        stop_event.clear()
        bot_thread = threading.Thread(target=bot_loop, daemon=True)
        bot_thread.start()
        print("\n[S] ▶ BOT BOSHLANDI\n")
    else:
        stop_event.set()
        running = False
        print("\n[S] ⏹ TO'XTATILDI\n")


def main():
    pyautogui.FAILSAFE = True
    print("═"*52)
    print("  DLS AUTO BOT  |  S = Start/Stop")
    print("═"*52)
    print(f"  Papka: {BUTTONS_DIR}\n")
    keyboard.add_hotkey("s", toggle)
    try:
        keyboard.wait()
    except KeyboardInterrupt:
        stop_event.set()
        sys.exit(0)

if __name__ == "__main__":
    main()