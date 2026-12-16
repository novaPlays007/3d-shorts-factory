from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_required_directories_exist():
    for relative in ("src", "blender", "content", "assets", "docs", "tests"):
        assert (ROOT / relative).is_dir()


def test_license_and_notices_exist():
    assert (ROOT / "LICENSE").is_file()
    assert (ROOT / "THIRD_PARTY_NOTICES.md").is_file()
