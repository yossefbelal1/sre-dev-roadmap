"""Focused validation tests; these do not dispatch workflows or update progress."""

import json

import pytest

import server


def test_public_projection_excludes_private_document_fields():
    projected = server._safe_public_payload({
        "schema_version": "1.0.0",
        "project": "sre-dev-roadmap",
        "private_master_profile": "must not escape",
        "experience_summary": {"learning_stage": "Module 2"},
        "items": [{"id": "module-01", "status": "Needs Review", "notes": "safe", "internal": "private"}],
        "history": [{"private": "not included"}],
    })
    assert "private_master_profile" not in projected
    assert "history" not in projected
    assert "internal" not in projected["items"][0]


def test_public_projection_rejects_sensitive_content():
    with pytest.raises(server.ProgressValidationError, match="privacy guard"):
        server._safe_public_payload({
            "project": "sre-dev-roadmap",
            "items": [{"id": "module-01", "status": "In Progress", "notes": "contact me at user@example.org"}],
        })


@pytest.mark.parametrize("item_id", ["unknown-item", "Module 01", "../module-01", "module-01;rm"])
def test_item_id_rejections(item_id):
    with pytest.raises(server.ProgressValidationError):
        server._validate_item_id(item_id, {"module-01"})


def test_valid_item_id_accepted_only_when_in_ledger():
    assert server._validate_item_id(" module-01 ", {"module-01"}) == "module-01"


@pytest.mark.parametrize("old", ["Not Started", "Blocked"])
def test_direct_completion_transitions_rejected(old):
    with pytest.raises(server.ProgressValidationError, match="Invalid transition"):
        server._check_transition(old, "Completed")


def test_allowed_transition_passes():
    server._check_transition("In Progress", "Completed")


def test_invalid_status_rejected():
    with pytest.raises(server.ProgressValidationError, match="allowed"):
        server._check_transition("In Progress", "Maybe")


def test_notes_reject_secrets_and_private_data():
    with pytest.raises(server.ProgressValidationError, match="privacy policy"):
        server._validate_notes("Token github_pat_" + "A" * 36)
    with pytest.raises(server.ProgressValidationError, match="privacy policy"):
        server._validate_notes("A note mentioning C:\\Users\\youssef\\file")


def test_evidence_requires_public_https():
    with pytest.raises(server.ProgressValidationError, match="HTTPS"):
        server._validate_evidence_url("http://example.org/proof")
    with pytest.raises(server.ProgressValidationError, match="localhost"):
        server._validate_evidence_url("https://localhost/proof")


