import os
import pytest
from unittest import mock

@pytest.fixture(autouse=True)
def clear_env(monkeypatch):
    # Clear environment variables relevant for tests to avoid leakage
    monkeypatch.delenv("AWS_ACCESS_KEY_ID", raising=False)
    monkeypatch.delenv("AWS_SECRET_ACCESS_KEY", raising=False)
    monkeypatch.delenv("AWS_SESSION_TOKEN", raising=False)
    monkeypatch.delenv("ED_USER", raising=False)
    monkeypatch.delenv("ED_PASS", raising=False)
    yield

@pytest.fixture
def fake_credentials(monkeypatch, tmp_path):
    """
    Fixture to patch subprocess.run to simulate credentials generation,
    and then set environment variables.
    """
    def fake_run(cmd, *args, **kwargs):
        # Simulate credentials.py side‐effect: set env vars
        os.environ["AWS_ACCESS_KEY_ID"] = "fake_access"
        os.environ["AWS_SECRET_ACCESS_KEY"] = "fake_secret"
        os.environ["AWS_SESSION_TOKEN"] = "fake_token"
        return mock.Mock(returncode=0)

    monkeypatch.setattr("subprocess.run", fake_run)
    yield

@pytest.fixture
def s3_client_stub(monkeypatch):
    """
    Fixture to patch boto3.client to use a fake client with stubbed download_file.
    """
    class DummyClient:
        def __init__(self):
            self.calls = []

        def download_file(self, Bucket, Key, Filename):
            # record invocation and simulate success
            self.calls.append((Bucket, Key, Filename))
            # maybe create an empty file to simulate download
            with open(Filename, "w") as f:
                f.write("dummy")

    dummy = DummyClient()
    monkeypatch.setattr("boto3.client", lambda *args, **kwargs: dummy)
    yield dummy
