import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.vector_checkpoint import VectorCheckpoint


def test_resume_after_torn_final_line_preserves_new_records(tmp_path):
    ckpt_file = tmp_path / "hadith.jsonl"
    # Simulate an abrupt crash mid-write leaving an unterminated torn JSON line.
    ckpt_file.write_text(
        '{"k": "h1", "v": [1.0, 2.0]}\n{"k": "h2", "v": [3.0',
        encoding="utf-8",
    )

    ckpt = VectorCheckpoint(str(ckpt_file))
    assert ckpt.get("h1") == [1.0, 2.0]
    assert ckpt.get("h2") is None

    # Appending a new record after resume must not concatenate onto the torn line.
    ckpt.put_many([("h3", [4.0, 5.0])])
    ckpt.close()

    reopened = VectorCheckpoint(str(ckpt_file))
    assert reopened.get("h1") == [1.0, 2.0]
    assert reopened.get("h3") == [4.0, 5.0]
    reopened.close()


def test_load_ignores_non_dict_or_incomplete_json_lines(tmp_path):
    ckpt_file = tmp_path / "hadith.jsonl"
    ckpt_file.write_text(
        '{"k": "h1", "v": [1.0]}\n123\n{"k": "missing_v"}\n',
        encoding="utf-8",
    )

    ckpt = VectorCheckpoint(str(ckpt_file))
    assert ckpt.get("h1") == [1.0]
    assert len(ckpt) == 1
    ckpt.close()
