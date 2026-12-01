"""D-055: built-in rules are ORnnn; the old OBnnn codes keep working."""

import hashlib

from ontoreview.config import ChecksConfig
from ontoreview.fixes.model import Suggestion, suggestion_from_dict
from ontoreview.quality_checks import REGISTRY
from ontoreview.quality_checks import rules as _rules  # noqa: F401  (registers the rules)
from ontoreview.rule_codes import canonical, legacy


def test_all_rules_use_or_codes():
    ids = [r.id for r in REGISTRY]
    assert len(ids) == 26
    assert all(i.startswith("OR") for i in ids)


def test_mapping_both_ways():
    assert canonical("OB019") == "OR019" and canonical("OR019") == "OR019"
    assert legacy("OR019") == "OB019" and legacy("FX001") == "FX001" and canonical("ROBOT:x") == "ROBOT:x"


def test_config_accepts_old_codes():
    c = ChecksConfig(disable=["OB019", "OR011"], severity={"OB013": "warning"})
    assert c.disable == ["OR019", "OR011"]
    assert c.severity == {"OR013": "warning"}


def test_suggestion_ids_unchanged_by_rename():
    s = Suggestion("OR011", "http://ex.org/A", "D", "Add a definition")
    old = hashlib.sha256(b"OB011|http://ex.org/A|Add a definition").hexdigest()[:12]
    assert s.id == old                                   # saved reviews and ignored ids still match
    restored = suggestion_from_dict({**s.to_dict(), "rule": "OB011"})
    assert restored.rule == "OR011" and restored.id == s.id
