import os
import boto3


class MissingSettingError(Exception):
    """Raised when a setting cannot be found in the environment or Parameter Store."""


PARAMETER_PREFIX = "/ctd/submission-alert/"


def get_setting(name, ssm_client=None):
    """Get a setting from the environment or AWS Parameter Store."""

    env_name = name.upper()
    value = os.getenv(env_name)

    if value is not None and value != "":
        return value

    parameter_name = f"{PARAMETER_PREFIX}{name}"

    if ssm_client is None:
        ssm_client = boto3.client("ssm", region_name="us-east-1")

    try:
        response = ssm_client.get_parameter(Name=parameter_name,
        WithDecryption=True)
    except ssm_client.exceptions.ParameterNotFound:
        raise MissingSettingError(f"Setting '{name}' is missing. Set environment variable '{env_name}' or create Parameter Store parameter '{parameter_name}'.")

    return response["Parameter"]["Value"]

def get_alert_settings(ssm_client=None):
    """Get all required alert settings."""
    
    return {
        "gradebook_token": get_setting("gradebook_token", ssm_client),
        "threshold": float(get_setting("submission_threshold", ssm_client))
    }