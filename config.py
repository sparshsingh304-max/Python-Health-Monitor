"""Loads settings from config.json and creates the check objects."""
import json
import os

from checks import CHECK_TYPES

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(BASE_DIR, "config.json")


def load_checks(config_file=CONFIG_FILE):
    with open(config_file, encoding="utf-8") as f:
        data = json.load(f)

    checks = []
    for entry in data["checks"]:
        settings = dict(entry)                 # copy, so we can safely pop
        check_type = settings.pop("type")
        # "~" means home folder; relative paths start from the project folder
        settings["path"] = os.path.join(BASE_DIR, os.path.expanduser(settings["path"]))
        checks.append(CHECK_TYPES[check_type](**settings))
    return checks
