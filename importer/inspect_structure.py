from pathlib import Path
from collections import Counter
import re
from importer.gedcom_config import GEDCOM_FILE

gedcom_path = GEDCOM_FILE

if not gedcom_path.exists():
    print("GEDCOM file not found!")
    raise SystemExit

with GEDCOM_FILE.open("r", encoding="utf-8-sig") as file:
    for line_number, line in enumerate(file, start=1):
        if line_number > 60:
            break

        parts = line.rstrip("\r\n").split(" ", 2)

        if len(parts) < 2:
            continue

        level = parts[0]
        tag = parts[1]

        # Only report whether a value exists, not the value itself.
        has_value = len(parts) > 2 and bool(parts[2].strip())

        print(
            f"Line {line_number}: "
            f"Level={level}, "
            f"Tag={tag}, "
            f"Has value={has_value}"
        )
