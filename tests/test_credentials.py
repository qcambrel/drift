import os
import pytest
import requests
from unittest import mock

def test_credentials_missing_env(monkeypatch):
    monkeypatch.delenv("ED_USER", raising=False)
    monkeypatch.delenv("ED_PASS", raising=False)
    with pytest.raises(Exception) as excinfo:
        # when module is imported, it should raise immediately
        import importlib
        importlib.reload(__import__("providers.credentials", fromlist=[""]))
    assert "ED_USER and ED_PASS environment variables must be set" in str(excinfo.value)

def test_credentials_success(monkeypatch, tmp_path):
    # Set environment vars
    monkeypatch.setenv("ED_USER", "user1")
    monkeypatch.setenv("ED_PASS", "pass1")

    # Mock requests.get to return fake credentials JSON
    fake_resp = mock.Mock()
    fake_resp.json.return_value = {
        "accessKeyId": "AK1",
        "secretAccessKey": "SK1",
        "sessionToken": "TK1"
    }
    monkeypatch.setattr("requests.get", lambda url, auth: fake_resp)

    # Reload module so code runs
    import importlib
    creds_module = importlib.reload(__import__("providers.credentials", fromlist=[""]))

    assert os.environ["AWS_ACCESS_KEY_ID"] == "AK1"
    assert os.environ["AWS_SECRET_ACCESS_KEY"] == "SK1"
    assert os.environ["AWS_SESSION_TOKEN"] == "TK1"
