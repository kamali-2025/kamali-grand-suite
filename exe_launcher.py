import os
import runpy
import sys

def resource_dir():
    return getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))

def main():
    base = resource_dir()
    os.chdir(base)
    if base not in sys.path:
        sys.path.insert(0, base)

    cosmos_path = os.path.join(base, "cosmos_genesis.py")
    src = open(cosmos_path, "r", encoding="utf-8").read()
    src = src.replace("while running:", "while running and frame < 1500:", 1)
    src = src.replace(
        "elif event.key == pygame.K_SPACE:",
        "elif event.key == pygame.K_RETURN:\n"
        "                running = False\n"
        "            elif event.key == pygame.K_SPACE:",
        1,
    )
    exec(compile(src, cosmos_path, "exec"), {"__name__": "__main__"})

    bio_dir = os.path.join(base, "bioevolution")
    bio_path = os.path.join(bio_dir, "KamaliUnifiedEvolution.pyw")
    os.chdir(bio_dir)
    if bio_dir not in sys.path:
        sys.path.insert(0, bio_dir)
    runpy.run_path(bio_path, run_name="__main__")

if __name__ == "__main__":
    main()
