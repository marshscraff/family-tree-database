from pathlib import Path


def parse_gedcom(file_path):
    records = []
    current_record = None
    tag_stack = []

    with Path(file_path).open(
        "r",
        encoding="utf-8-sig"
    ) as file:

        for line in file:
            line = line.rstrip("\r\n")

            if not line:
                continue

            parts = line.split(" ", 2)

            level = int(parts[0])

            if len(parts) == 3:
                if parts[1].startswith("@") and parts[1].endswith("@"):
                    record_id = parts[1]
                    tag = parts[2].split(" ", 1)[0]
                    value = parts[2][len(tag):].strip()
                else:
                    record_id = None
                    tag = parts[1]
                    value = parts[2]
            else:
                record_id = None
                tag = parts[1]
                value = None

            if level == 0:
                current_record = {
                    "record_id": record_id,
                    "record_type": tag,
                    "tags": []
                }

                records.append(current_record)
                tag_stack = []

                continue

            if current_record is None:
                continue

            while tag_stack and tag_stack[-1]["level"] >= level:
                tag_stack.pop()

            new_tag = {
                "tag": tag,
                "value": value,
                "level": level,
                "children": []
            }

            if tag_stack:
                tag_stack[-1]["children"].append(new_tag)
            else:
                current_record["tags"].append(new_tag)

            tag_stack.append(new_tag)

    return records