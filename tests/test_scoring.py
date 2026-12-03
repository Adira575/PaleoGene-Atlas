import pytest
from paleogene.scoring import score_candidate, Weights

def test_score_normalises_percent_identity():
    result = score_candidate({"orthology_confidence":"1","sequence_identity":"80","trait_support":"1","evidence_quality":"1"})
    assert result["components"]["conservation"] == pytest.approx(0.8)
    assert 0 <= result["score"] <= 1

def test_missing_evidence_is_flagged():
    assert "sequence_identity" in score_candidate({"gene_id":"x"})["missing_evidence"]

def test_bad_weights_rejected():
    with pytest.raises(ValueError): score_candidate({}, Weights(0,0,0,0))
