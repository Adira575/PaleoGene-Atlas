from dataclasses import dataclass

@dataclass(frozen=True)
class Weights:
    orthology: float = 0.35
    conservation: float = 0.25
    trait_support: float = 0.25
    evidence_quality: float = 0.15

    def validate(self):
        values = [self.orthology, self.conservation, self.trait_support, self.evidence_quality]
        if any(v < 0 for v in values) or sum(values) <= 0:
            raise ValueError("weights must be non-negative and sum to a positive value")

def score_candidate(row: dict, weights: Weights = Weights()) -> dict:
    weights.validate()
    def number(key):
        raw = row.get(key, "")
        if raw in (None, ""): return 0.0
        value = float(raw)
        if key == "sequence_identity" and value > 1: value /= 100.0
        return min(1.0, max(0.0, value))
    components = {"orthology": number("orthology_confidence"),
        "conservation": number("sequence_identity"), "trait_support": number("trait_support"),
        "evidence_quality": number("evidence_quality")}
    total = weights.orthology + weights.conservation + weights.trait_support + weights.evidence_quality
    score = (components["orthology"]*weights.orthology + components["conservation"]*weights.conservation +
        components["trait_support"]*weights.trait_support + components["evidence_quality"]*weights.evidence_quality) / total
    missing = [k for k in ("orthology_confidence","sequence_identity","trait_support","evidence_quality") if row.get(k,"") in (None,"")]
    return {"score": round(score,4), "components": components, "missing_evidence": missing,
        "evidence_source": row.get("evidence_source","")}
