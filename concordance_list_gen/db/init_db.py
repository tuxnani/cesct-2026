"""Initialize and pre-populate `db/lexicon.db` for development & PyInstaller bundling."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from db.database import LexiconDatabase


def main() -> None:
    db_file = ROOT / "db" / "lexicon.db"
    if db_file.exists():
        db_file.unlink()
    db = LexiconDatabase(db_path=db_file)
    print(f"Initialized SQLite database at: {db_file}")
    print(f"  Sandhi rules     : {len(db.get_sandhi_rules())}")
    print(f"  Vibhakti suffixes: {len(db.get_vibhakti_suffixes())}")
    print(f"  Lexicon entries  : {len(db.get_all_lexicon_entries())}")
    print(f"  Sample poems     : {len(db.get_sample_poems())}")


if __name__ == "__main__":
    main()
