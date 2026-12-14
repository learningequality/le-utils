#!/usr/bin/env python3
import argparse
import json
import logging
import os
import sys
from typing import Any
from typing import Dict
from typing import Optional

import langcodes
import pycountry

from le_utils.constants.languages import generate_list

SPEC_PATH = os.path.join(os.path.dirname(__file__), "..", "spec", "constants-languages.json")


def load_spec(path: str) -> Dict[str, Any]:
    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, ValueError) as e:
        sys.exit(f"Error loading {path}: {e}")


def save_spec(spec: Dict[str, Any], path: str) -> None:
    with open(path, "w", encoding="utf-8") as file:
        file.write(json.dumps(spec, indent=4, ensure_ascii=False) + "\n")
    print(f"Spec saved to {path}")


def _get_pycountry_language(code):
    language = pycountry.languages.get(alpha_2=code) or pycountry.languages.get(alpha_3=code)
    if not language:
        return {}
    data = {
        "code": language.alpha_2 if hasattr(language, "alpha_2") else language.alpha_3,
        "name": language.name,
    }
    if hasattr(language, "common_name"):
        data["native_name"] = language.common_name
    return data


RTL_SCRIPTS = {"Arab", "Hebr", "Thaa", "Syrc", "Mand", "Samr", "Nkoo"}


def get_language_info(query: str) -> Optional[Dict[str, str]]:
    """Get language information using langcodes and pycountry."""
    # Try to parse as a language code first
    data = {}
    try:
        lang = langcodes.get(query)
    except ValueError:
        try:
            lang = langcodes.find(query)
        except LookupError:
            lang = None
    if not lang:
        return _get_pycountry_language(query) or None

    data["code"] = lang.to_tag()

    # Get the language name in English
    data["name"] = lang.display_name()

    # Try to get the native name
    data["native_name"] = lang.autonym() or data["name"]

    if data["native_name"] == data["name"]:
        data.update(_get_pycountry_language(data["code"]))

    # Detect RTL from script
    try:
        script = lang.maximize().script
        if script in RTL_SCRIPTS:
            data["rtl"] = True
    except Exception:
        logging.warning("Could not detect script direction for %s", query)

    return data


def add_language(spec, query, confirm=False):
    """Look up a language and add its record to the spec.

    Returns True if the language was added, False otherwise.
    """
    language_info = get_language_info(query)
    if not language_info:
        print(f"Language not found: {query}")
        return False

    code = language_info["code"]
    name = language_info["name"]
    native_name = language_info["native_name"]

    print(f"\nFound language: {code} - {name} ({native_name})")

    existing = next((record for record in spec["records"] if record["id"] == code), None)
    if existing:
        print(f"Warning: '{code}' already exists: {existing['name']} ({existing['native_name']})")

    if confirm and input("Add this language? (Y/N): ").lower() != "y":
        print("Language not added.")
        return False

    (language,) = generate_list({code: {"name": name, "native_name": native_name, "rtl": bool(language_info.get("rtl"))}})
    records = [record for record in spec["records"] if record["id"] != code]
    records.append({"id": code, **language._asdict()})
    spec["records"] = sorted(records, key=lambda record: record["id"])
    print(f"Added language: {name}")
    return True


def main():
    parser = argparse.ArgumentParser(description="Add languages to spec/constants-languages.json")
    parser.add_argument(
        "languages",
        nargs="*",
        help="Language names or codes to add (non-interactive mode)",
    )
    args = parser.parse_args()

    spec = load_spec(SPEC_PATH)
    print(f"Loaded {len(spec['records'])} language records.")

    added = 0
    if args.languages:
        # Non-interactive: add all specified languages and save
        for query in args.languages:
            if add_language(spec, query):
                added += 1
    else:
        while True:
            query = input("\nEnter language name or code to add (or press Enter to finish): ")
            if not query:
                break
            if add_language(spec, query, confirm=True):
                added += 1

        if input("\nSave changes to the spec? (Y/N): ").lower() != "y":
            return

    if added:
        save_spec(spec, SPEC_PATH)
        print(f"\nAdded {added} language(s).")
    else:
        print("\nNo languages were added.")


if __name__ == "__main__":
    print("Language Manager: Add new languages to spec/constants-languages.json")
    print("---------------------------------------------------")
    main()
    print("Program finished.")
