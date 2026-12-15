import ctypes
from ctypes import wintypes
import os
import subprocess
import sys
import time
import pygame

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
COSMOS_SCRIPT = os.path.join(BASE_DIR, "cosmos_genesis.py")
END_FRAME = 1500

def find_bioevolution_script():
    local = os.path.join(BASE_DIR, "bioevolution", "KamaliUnifiedEvolution.pyw")
    if os.path.isfile(local):
        return local
    raise FileNotFoundError(f"Missing: {local}")

def show_transition_screen():
    screen = pygame.display.get_surface()
    if screen is None:
        return
    w, h = screen.get_size()
    screen.fill((8, 12, 24))
    font_big = pygame.font.SysFont("segoeui", 32, bold=True)
    font_small = pygame.font.SysFont("segoeui", 20)
    t1 = font_big.render("Cosmic Genesis Complete", True, (255, 255, 255))
    t2 = font_small.render(
        "Launching Stage 2: Bio-Evolution (3D Protein Folding -> Macro-Evolution)...",
        True,
        (170, 205, 240),
    )
    screen.blit(t1, t1.get_rect(center=(w // 2, h // 2 - 20)))
    screen.blit(t2, t2.get_rect(center=(w // 2, h // 2 + 24)))
    pygame.display.flip()

def pid_has_visible_window(target_pid):
    user32 = ctypes.windll.user32
    found = False
    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def callback(hwnd, _lparam):
        nonlocal found
        if user32.IsWindowVisible(hwnd):
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if pid.value == target_pid and user32.GetWindowTextLengthW(hwnd) > 0:
                found = True
                return False
        return True

    user32.EnumWindows(WNDENUMPROC(callback), 0)
    return found

def main():
    bio_script = find_bioevolution_script()
    bio_dir = os.path.dirname(bio_script)

    src = open(COSMOS_SCRIPT, "r", encoding="utf-8").read()
    src = src.replace(
        "while running:",
        f"while running and frame < {END_FRAME}:",
        1,
    )
    src = src.replace(
        "elif event.key == pygame.K_SPACE:",
        "elif event.key == pygame.K_RETURN:\n"
        "                running = False\n"
        "            elif event.key == pygame.K_SPACE:",
        1,
    )
    src = src.replace("pygame.quit()", "SHOW_BRIDGE()", 1)

    os.chdir(BASE_DIR)
    if BASE_DIR not in sys.path:
        sys.path.insert(0, BASE_DIR)

    ns = {"__name__": "__main__", "SHOW_BRIDGE": show_transition_screen}
    exec(compile(src, COSMOS_SCRIPT, "exec"), ns)

    proc = subprocess.Popen([sys.executable, bio_script], cwd=bio_dir)
    deadline = time.time() + 30.0
    while proc.poll() is None and time.time() < deadline:
        pygame.event.pump()
        if pid_has_visible_window(proc.pid):
            break
        time.sleep(0.05)

    pygame.quit()
    while proc.poll() is None:
        time.sleep(0.1)

if __name__ == "__main__":
    main()
