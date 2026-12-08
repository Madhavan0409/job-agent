"""Profile editor: local overrides merged over the canonical YAML."""

from __future__ import annotations

from types import SimpleNamespace

from app.config import CONFIG_DIR
from app.domain import profile as profile_mod


def test_overrides_merge_without_touching_the_canonical_file(tmp_path, monkeypatch):
    monkeypatch.setattr(profile_mod, "OVERRIDES_PATH", tmp_path / "profile.local.yaml")
    base = {
        "candidate": {
            "full_name": "Base",
            "skills": {"core": ["Python"]},
            "answers": {"notice_period": "30 days"},
        }
    }
    settings = SimpleNamespace(profile=base)
    before = (CONFIG_DIR / "profile.yaml").read_bytes()

    profile_mod.save_overrides(
        {"candidate": {"full_name": "Override", "skills": {"core": ["Python", "SQL"]}}}
    )
    merged = profile_mod.effective_profile(settings)

    assert merged["candidate"]["full_name"] == "Override"
    assert merged["candidate"]["skills"]["core"] == ["Python", "SQL"]
    assert merged["candidate"]["answers"]["notice_period"] == "30 days"
    assert (CONFIG_DIR / "profile.yaml").read_bytes() == before
    assert profile_mod.reset_overrides() is True
    assert profile_mod.load_overrides() == {}


def test_profile_page_renders(client):
    page = client.get("/profile")
    assert page.status_code == 200
    assert "Candidate profile" in page.text
    assert "config/profile.local.yaml" in page.text


def test_profile_save_writes_overrides_and_reset(client, monkeypatch, tmp_path):
    monkeypatch.setattr(profile_mod, "OVERRIDES_PATH", tmp_path / "profile.local.yaml")
    before = (CONFIG_DIR / "profile.yaml").read_bytes()

    response = client.post(
        "/profile",
        data={
            "full_name": "Madhavan C",
            "headline": "AI Engineer",
            "email": "candidate@example.com",
            "phone": "",
            "location": "Bengaluru, Karnataka, India",
            "notice_period": "Immediate",
            "skills_core": "Python, SQL, RAG",
            "expected_ctc": "",
            "current_ctc": "",
            "bca_year": "2024",
            "mca_status": "Pursuing",
            "mca_year": "2027",
            "remote": "1",
            "relocate": "1",
        },
        follow_redirects=False,
    )
    assert response.status_code == 303

    saved = profile_mod.load_overrides()
    candidate = saved["candidate"]
    assert candidate["willing_relocate"] is True
    assert candidate["skills"]["core"] == ["Python", "SQL", "RAG"]
    assert candidate["answers"]["expected_ctc"] is None
    mca = [row for row in candidate["education"] if "MCA" in row["degree"].upper()][0]
    assert mca["status"] == "Pursuing"
    bca = [row for row in candidate["education"] if "BCA" in row["degree"].upper()][0]
    assert bca["year"] == "2024"
    assert (CONFIG_DIR / "profile.yaml").read_bytes() == before

    reset = client.post("/profile/reset", follow_redirects=False)
    assert reset.status_code == 303
    assert not (tmp_path / "profile.local.yaml").exists()


def test_profile_save_rejects_an_invalid_email(client, monkeypatch, tmp_path):
    monkeypatch.setattr(profile_mod, "OVERRIDES_PATH", tmp_path / "profile.local.yaml")
    page = client.post("/profile", data={"full_name": "A", "email": "not-an-email"})
    assert page.status_code == 200
    assert "valid email" in page.text
    assert not (tmp_path / "profile.local.yaml").exists()
