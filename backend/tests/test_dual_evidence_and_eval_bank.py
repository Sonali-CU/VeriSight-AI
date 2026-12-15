"""Integration & verification tests for Dual Real/Fake Evidence, System Overview, and 10R/10F Eval Bank."""

import json
from pathlib import Path
from fastapi.testclient import TestClient

from backend.app.main import app

PROJECT_ROOT = Path(__file__).resolve().parents[2]
EVAL_BANK_DIR = PROJECT_ROOT / "data" / "eval_bank"
EVAL_RESULTS_PATH = PROJECT_ROOT / "models" / "eval_bank_results.json"

client = TestClient(app)


def test_eval_bank_manifest_has_10_real_10_fake_all_modalities():
    manifest_path = EVAL_BANK_DIR / "eval_bank_manifest.json"
    assert manifest_path.is_file(), f"Missing manifest: {manifest_path}"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    for modality in ("image", "audio", "video", "fusion"):
        items = manifest.get(modality, [])
        assert len(items) == 20, f"{modality} expected 20 samples, got {len(items)}"
        real_items = [x for x in items if x["ground_truth"] == "REAL"]
        fake_items = [x for x in items if x["ground_truth"] == "FAKE"]
        assert len(real_items) == 10, f"{modality} expected 10 REAL samples"
        assert len(fake_items) == 10, f"{modality} expected 10 FAKE samples"
        for item in items:
            fpath = EVAL_BANK_DIR / modality / item["filename"]
            assert fpath.is_file() and fpath.stat().st_size > 0, f"Missing eval file: {fpath}"


def test_eval_bank_results_summary_valid():
    assert EVAL_RESULTS_PATH.is_file(), f"Missing eval results: {EVAL_RESULTS_PATH}"
    results = json.loads(EVAL_RESULTS_PATH.read_text(encoding="utf-8"))
    modalities = results.get("modalities", {})
    for modality in ("image", "audio", "video", "fusion"):
        mod_res = modalities.get(modality)
        assert mod_res is not None, f"Missing benchmark results for {modality}"
        assert mod_res["total"] == 20
        assert mod_res["real_count"] == 10
        assert mod_res["fake_count"] == 10
        assert 0.0 <= mod_res["accuracy"] <= 1.0
        cm = mod_res["confusion"]
        assert cm["tp"] + cm["tn"] + cm["fp"] + cm["fn"] == 20


def test_system_overview_and_eval_endpoints():
    ov_res = client.get("/api/v1/system/overview")
    assert ov_res.status_code == 200
    ov = ov_res.json()
    assert "plain_language_how_it_works" in ov and len(ov["plain_language_how_it_works"]) > 40
    assert len(ov.get("pipeline_stages", [])) >= 4
    for stage in ov["pipeline_stages"]:
        assert stage.get("layman_summary")
        assert stage.get("technical_details")
    df2024 = ov.get("deepfake_eval_2024", {})
    assert df2024.get("dataset") == "nuriachandra/Deepfake-Eval-2024"
    # Ensure no credentials ever leak
    assert "hf_" not in json.dumps(ov)

    bank_res = client.get("/api/v1/eval/bank")
    assert bank_res.status_code == 200
    bank_payload = bank_res.json()
    assert "bank" in bank_payload
    assert len(bank_payload["bank"].get("image", [])) == 20

    first_img = bank_payload["bank"]["image"][0]["filename"]
    sample_res = client.get(f"/api/v1/eval/sample/image/{first_img}")
    assert sample_res.status_code == 200
    assert len(sample_res.content) > 1000


def test_dual_evidence_and_layman_proof_returned_for_image_and_audio():
    img_path = PROJECT_ROOT / "demo_samples" / "01_Authentic_Human_Face.jpeg"
    with img_path.open("rb") as f:
        res = client.post("/api/v1/predict/image", files={"file": (img_path.name, f, "image/jpeg")})
    assert res.status_code == 200
    r = res.json()["result"]
    assert isinstance(r.get("real_evidence"), list)
    assert isinstance(r.get("fake_evidence"), list)
    assert len(r["real_evidence"]) + len(r["fake_evidence"]) >= 2
    assert isinstance(r.get("technical_explanation"), str) and len(r["technical_explanation"]) > 20
    assert isinstance(r.get("layman_explanation"), str) and len(r["layman_explanation"]) > 20
    assert r.get("why_classified")

    spoof_audio = PROJECT_ROOT / "demo_samples" / "03_AI_Synthesized_Spoof_Voice.flac"
    with spoof_audio.open("rb") as f:
        ares = client.post("/api/v1/predict/audio", files={"file": (spoof_audio.name, f, "audio/flac")})
    assert ares.status_code == 200
    ar = ares.json()["result"]
    assert isinstance(ar.get("real_evidence"), list)
    assert isinstance(ar.get("fake_evidence"), list)
    assert isinstance(ar.get("technical_explanation"), str) and len(ar["technical_explanation"]) > 20
    assert isinstance(ar.get("layman_explanation"), str) and len(ar["layman_explanation"]) > 20
    assert len(ar["fake_evidence"]) >= 1
