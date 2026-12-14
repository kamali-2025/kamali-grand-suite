import os
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECTS_ROOT = os.path.dirname(os.path.dirname(BASE_DIR))
COSMOS_SCRIPT = os.path.join(BASE_DIR, "cosmos_genesis.py")
END_FRAME = 1500


def find_bioevolution_script():
    for root, _, files in os.walk(PROJECTS_ROOT):
        for name in files:
            if not name.endswith((".py", ".pyw")) or name.startswith(("build_", "patch_")):
                continue
            full_path = os.path.join(root, name)
            if full_path in {COSMOS_SCRIPT, os.path.abspath(__file__)}:
                continue
            try:
                text = open(full_path, "r", encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            if "Kamali Unified Evolution Suite" in text:
                return full_path
    raise FileNotFoundError(
        f"Could not find the Bio-Evolution script inside {PROJECTS_ROOT}"
    )


def run_genesis_stage():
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
    runner_code = (
        f"import os, sys\n"
        f"os.chdir({BASE_DIR!r})\n"
        f"sys.path.insert(0, {BASE_DIR!r})\n"
        f"exec(compile({src!r}, {COSMOS_SCRIPT!r}, 'exec'), {{'__name__': '__main__'}})\n"
    )
    subprocess.run([sys.executable, "-c", runner_code], cwd=BASE_DIR, check=False)


def run_bioevolution_stage(script_path):
    subprocess.run(
        [sys.executable, script_path],
        cwd=os.path.dirname(script_path),
        check=False,
    )


def main():
    bio_script = find_bioevolution_script()
    run_genesis_stage()
    run_bioevolution_stage(bio_script)


if __name__ == "__main__":
    main()
