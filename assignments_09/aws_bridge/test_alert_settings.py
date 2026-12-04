import boto3
import pytest
from moto import mock_aws
from alert_settings import (
    MissingSettingError,
    get_setting,
    get_alert_settings,
)


@pytest.fixture
def ssm(monkeypatch):
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")
    monkeypatch.delenv("GRADEBOOK_TOKEN", raising=False)
    monkeypatch.delenv("SUBMISSION_THRESHOLD", raising=False)
    with mock_aws():
        yield boto3.client("ssm", region_name="us-east-1")

# Test 1 — Environment variable takes priority
def test_environment_variable_has_priority(ssm, monkeypatch):
    ssm.put_parameter(
        Name="/ctd/submission-alert/gradebook_token",
        Value="parameter-token",
        Type="String",
    )

    monkeypatch.setenv("GRADEBOOK_TOKEN", "environment-token")

    result = get_setting("gradebook_token", ssm)

    assert result == "environment-token"

# Test 2 — Parameter Store fallback
def test_parameter_store_fallback(ssm):
    ssm.put_parameter(
        Name="/ctd/submission-alert/gradebook_token",
        Value="parameter-token",
        Type="String",
    )

    result = get_setting("gradebook_token", ssm)

    assert result == "parameter-token"


# Test 3 — SecureString decryption
def test_secure_string_decryption(ssm):
    ssm.put_parameter(
        Name="/ctd/submission-alert/gradebook_token",
        Value="my-secret-token",
        Type="SecureString",
    )

    result = get_setting("gradebook_token", ssm)

    assert result == "my-secret-token"


# Test 4 — Ignore an empty environment variable
def test_empty_environment_variable_uses_parameter_store(ssm, monkeypatch):
    ssm.put_parameter(
        Name="/ctd/submission-alert/gradebook_token",
        Value="parameter-token",
        Type="String",
    )

    monkeypatch.setenv("GRADEBOOK_TOKEN", "")

    result = get_setting("gradebook_token", ssm)

    assert result == "parameter-token"


# Test 5 — Missing setting raises an exception
def test_missing_setting_raises_error(ssm):
    with pytest.raises(MissingSettingError, match="gradebook_token"):
        get_setting("gradebook_token", ssm)


# Test 6 — get_alert_settings() returns the correct types
def test_get_alert_settings_returns_correct_types(ssm):
    ssm.put_parameter(
        Name="/ctd/submission-alert/gradebook_token",
        Value="my-secret-token",
        Type="SecureString",
    )

    ssm.put_parameter(
        Name="/ctd/submission-alert/submission_threshold",
        Value="80",
        Type="String",
    )

    result = get_alert_settings(ssm)

    assert result["gradebook_token"] == "my-secret-token"
    assert isinstance(result["gradebook_token"], str)

    assert result["threshold"] == 80.0
    assert isinstance(result["threshold"], float)


def test_environment_path_needs_no_aws(monkeypatch):
    def no_aws(*args, **kwargs):
        pytest.fail(
            "get_setting created an AWS client even though the environment variable was set"
        )

    monkeypatch.setattr("alert_settings.boto3.client", no_aws)
    monkeypatch.setenv("GRADEBOOK_TOKEN", "environment-token")

    result = get_setting("gradebook_token")

    assert result == "environment-token"
