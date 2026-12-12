"""Tests for strict YAML rule-configuration validation."""

from pathlib import Path

import pytest
import yaml

from workday_quality.validators import RuleConfigurationError, load_rules

PROJECT_ROOT = Path(__file__).resolve().parents[1]
VALID_RULES = PROJECT_ROOT / "config" / "benefits_rules.yaml"


def _write_rules(tmp_path: Path, content: dict) -> Path:
    path = tmp_path / "rules.yaml"
    path.write_text(yaml.safe_dump(content, sort_keys=False), encoding="utf-8")
    return path


def test_existing_benefits_configuration_is_valid() -> None:
    rules = load_rules(VALID_RULES)
    assert "Worker_ID" in rules["required_columns"]


def test_unknown_configuration_key_is_rejected(tmp_path: Path) -> None:
    rules = yaml.safe_load(VALID_RULES.read_text(encoding="utf-8"))
    rules["requred_fields"] = ["Worker_ID"]
    with pytest.raises(RuleConfigurationError, match="Unsupported configuration key"):
        load_rules(_write_rules(tmp_path, rules))


def test_allowed_values_must_be_a_list(tmp_path: Path) -> None:
    rules = yaml.safe_load(VALID_RULES.read_text(encoding="utf-8"))
    rules["allowed_values"]["Coverage_Tier"]["values"] = "EE"
    with pytest.raises(RuleConfigurationError, match="non-empty list of strings"):
        load_rules(_write_rules(tmp_path, rules))


def test_rule_field_must_be_declared_as_a_required_column(tmp_path: Path) -> None:
    rules = yaml.safe_load(VALID_RULES.read_text(encoding="utf-8"))
    rules["date_fields"].append("Hire_Date")
    with pytest.raises(RuleConfigurationError, match="not declared in 'required_columns'"):
        load_rules(_write_rules(tmp_path, rules))


def test_date_relationship_must_reference_date_fields(tmp_path: Path) -> None:
    rules = yaml.safe_load(VALID_RULES.read_text(encoding="utf-8"))
    rules["date_relationships"][0]["end_field"] = "Worker_ID"
    with pytest.raises(RuleConfigurationError, match="must both appear in 'date_fields'"):
        load_rules(_write_rules(tmp_path, rules))


def test_duplicate_required_columns_are_rejected(tmp_path: Path) -> None:
    rules = yaml.safe_load(VALID_RULES.read_text(encoding="utf-8"))
    rules["required_columns"].append("Worker_ID")
    with pytest.raises(RuleConfigurationError, match="duplicate entries"):
        load_rules(_write_rules(tmp_path, rules))
