
from pathlib import Path
from collections import Counter
import re
from importer.gedcom_config import GEDCOM_FILE

gedcom_path = GEDCOM_FILE

if not gedcom_path.exists():
    print("GEDCOM file not found!")
    raise SystemExit

record_counts = Counter()
version = "Unknown"

with gedcom_path.open("r", encoding="utf-8-sig", errors="replace") as file:
    for line in file:
        line = line.strip()

        # Identify the GEDCOM version
        if re.match(r"^2 VERS ", line):
            version = line.split(" ", 2)[-1]

        # Count top-level records without displaying names
        match = re.match(r"^0 @[^@]+@ (\w+)$", line)

        if match:
            record_counts[match.group(1)] += 1

print("GEDCOM inspection complete!")
print("Version:", version)
print("Record counts:")

for record_type, count in sorted(record_counts.items()):
    print(f"  {record_type}: {count}")
