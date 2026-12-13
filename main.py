"""PySentinel - run all health checks, or show a failure summary."""
import json
import os
import sys
from datetime import datetime

sys.dont_write_bytecode = True  # no __pycache__ files in the scanned folder

from config import BASE_DIR, load_checks

HISTORY_FILE = os.path.join(BASE_DIR, "history.json")
MAX_HISTORY = 50

COLOURS = {"OK": "\033[92m", "WARN": "\033[93m", "FAIL": "\033[91m"}
RESET = "\033[0m"


def load_history():
    try:
        with open(HISTORY_FILE, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []  # first run
    except json.JSONDecodeError:
        os.replace(HISTORY_FILE, HISTORY_FILE + ".bak")  # keep the damaged file
        print("history.json was damaged; saved it as history.json.bak")
        return []


def save_history(results):
    history = load_history()
    history.append(
        {"time": datetime.now().isoformat(timespec="seconds"), "results": results}
    )
    history = history[-MAX_HISTORY:]  # keep only the newest 50 runs
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)


def run_checks():
    try:
        checks = load_checks()
    except (OSError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"Problem in config.json: {error!r}")

    results = []
    for check in checks:
        try:
            result = check.run()
        except Exception as error:  # one broken check must not stop the others
            result = check.result("FAIL", f"Check crashed: {error}")
        results.append(result)
        colour = COLOURS[result["status"]]
        print(f"{colour}[{result['status']:<4}]{RESET} {result['name']}: {result['detail']}")

    save_history(results)


def show_summary():
    history = load_history()
    if not history:
        print("No history yet. Run: python main.py")
        return

    failures = {}
    for run in history:
        for result in run["results"]:
            failures.setdefault(result["name"], 0)
            if result["status"] == "FAIL":
                failures[result["name"]] += 1

    print(f"Failures in the last {len(history)} run(s):")
    for name, count in failures.items():
        print(f"  {name}: {count}")


if __name__ == "__main__":
    os.system("")  # lets Windows terminals show ANSI colours
    if "--summary" in sys.argv:
        show_summary()
    else:
        run_checks()
