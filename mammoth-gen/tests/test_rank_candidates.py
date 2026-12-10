import importlib.util
from pathlib import Path

SCRIPT=Path(__file__).parents[1]/"scripts"/"run_comparative_pipeline.py"
spec=importlib.util.spec_from_file_location("pipeline",SCRIPT)
pipeline=importlib.util.module_from_spec(spec); spec.loader.exec_module(pipeline)

def test_optional_score():
    assert pipeline.parse_optional("0.75")==0.75
    assert pipeline.parse_optional("") is None

def test_score_range_validation():
    try:
        pipeline.parse_optional("1.2")
    except ValueError:
        pass
    else:
        raise AssertionError("Out-of-range evidence scores must fail")
