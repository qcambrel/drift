import os
import pytest
import logging
import botocore
from providers import datasets

def test_aws_credentials_with_env(monkeypatch):
    # Set environment variables
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "id123")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "sec456")
    monkeypatch.setenv("AWS_SESSION_TOKEN", "tok789")

    creds = datasets.aws_credentials()
    assert creds == ("id123", "sec456", "tok789")

def test_aws_credentials_generate_when_missing(monkeypatch, fake_credentials):
    # Ensure no AWS env vars initially
    monkeypatch.delenv("AWS_ACCESS_KEY_ID", raising=False)
    monkeypatch.delenv("AWS_SECRET_ACCESS_KEY", raising=False)
    monkeypatch.delenv("AWS_SESSION_TOKEN", raising=False)

    creds = datasets.aws_credentials()
    assert creds == ("fake_access", "fake_secret", "fake_token")

def test_handler_success_download(tmp_path, monkeypatch, s3_client_stub, fake_credentials, caplog):
    # Prepare event
    event = {"bucket_prefix": "my-bucket", "dataset": "mydata"}

    # Use a temporary directory for data
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    monkeypatch.chdir(tmp_path)
    # Change working directory or relative path if needed
    # But for simplicity, assume "../data" resolves to tmp_path/data
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "id")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "sec")
    monkeypatch.setenv("AWS_SESSION_TOKEN", "tok")

    caplog.set_level(logging.INFO)
    datasets.handler(event)

    # Check that download_file was called with correct params
    relative_path = "/".join(str(data_dir / "mydata.nc").split("/")[-2:])
    assert s3_client_stub.calls == [("my-bucket", "mydata.nc", relative_path)]

    # Check logs contain expected messages
    assert "Initializing S3 client" in caplog.text
    assert "Downloading dataset mydata" in caplog.text

def test_handler_404_error(monkeypatch, tmp_path, fake_credentials, caplog):
    # Patch boto3.client to raise 404 error
    class FailingClient:
        def download_file(self, Bucket, Key, Filename):
            err = botocore.exceptions.ClientError(
                {"Error": {"Code": "404", "Message": "Not Found"}},
                "DownloadFile"
            )
            raise err

    monkeypatch.setattr("boto3.client", lambda *args, **kwargs: FailingClient())

    event = {"bucket_prefix": "bucketX", "dataset": "notthere"}

    with pytest.raises(botocore.exceptions.ClientError):
        datasets.handler(event)

    assert "(404) Dataset notthere not found" in caplog.text

def test_handler_other_error(monkeypatch, tmp_path, fake_credentials, caplog):
    class FailingClient2:
        def download_file(self, Bucket, Key, Filename):
            err = botocore.exceptions.ClientError(
                {"Error": {"Code": "500", "Message": "Server Error"}},
                "DownloadFile"
            )
            raise err

    monkeypatch.setattr("boto3.client", lambda *args, **kwargs: FailingClient2())

    event = {"bucket_prefix": "bucketY", "dataset": "bad"}

    with pytest.raises(botocore.exceptions.ClientError):
        datasets.handler(event)

    assert "Failed to download dataset bad" in caplog.text
