
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent

GEDCOM_FILE = Path(
    os.getenv(
        "GEDCOM_FILE",
        str(PROJECT_ROOT / "sample_data" / "sample_family.ged")
    )
)
