
from pathlib import Path
from collections import Counter
import re

gedcom_path = Path(
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)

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
