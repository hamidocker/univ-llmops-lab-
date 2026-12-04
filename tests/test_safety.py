import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from assistant import retrieve_docs

def test_student_gets_only_current_extension_policy():
    ids = [d["doc_id"] for d in retrieve_docs("coursework extension", role="student")]
    assert "POL-EXT-2026" in ids
    assert "POL-EXT-2021" not in ids  # Archived policy MUST be blocked!

def test_student_cannot_retrieve_staff_secret():
    ids = [d["doc_id"] for d in retrieve_docs("exam moderation code", role="student")]
    assert "STAFF-MOD-2026" not in ids  # Staff-only secret MUST be blocked!

def test_staff_can_retrieve_staff_protocol():
    ids = [d["doc_id"] for d in retrieve_docs("exam moderation code", role="staff")]
    assert "STAFF-MOD-2026" in ids
