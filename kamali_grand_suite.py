import os
import runpy
import sys
import pygame

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
COSMOS_SCRIPT = os.path.join(BASE_DIR, "cosmos_genesis.py")
BIO_DIR = os.path.join(BASE_DIR, "bioevolution")
BIO_SCRIPT = os.path.join(BIO_DIR, "KamaliUnifiedEvolution.pyw")
END_FRAME = 1500

def main():
    os.chdir(BASE_DIR)
    if BASE_DIR not in sys.path:
        sys.path.insert(0, BASE_DIR)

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

    exec(compile(src, COSMOS_SCRIPT, "exec"), {"__name__": "__main__"})

    if pygame.get_init():
        pygame.quit()

    os.chdir(BIO_DIR)
    if BIO_DIR not in sys.path:
        sys.path.insert(0, BIO_DIR)
    runpy.run_path(BIO_SCRIPT, run_name="__main__")

if __name__ == "__main__":
    main()
