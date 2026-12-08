from pathlib import Path
from collections import Counter
import re
from importer.gedcom_config import GEDCOM_FILE

gedcom_path = GEDCOM_FILE

if not gedcom_path.exists():
    print("GEDCOM file not found!")
    raise SystemExit


tag_counts = Counter()

with gedcom_path.open("r", encoding="utf-8-sig", errors="replace") as file:
    for line in file:
        match = re.match(
            r"^\d+\s+(?:@[^@]+@\s+)?([A-Za-z0-9_]+)(?:\s|$)",
            line.strip()
        )

        if match:
            tag_counts[match.group(1)] += 1

print("GEDCOM tag inventory:")
print()

for tag, count in tag_counts.most_common():
    print(f"{tag:15} {count}")
