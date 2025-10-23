import os
import requests

user = os.getenv("ED_USER", "")
passw = os.getenv("ED_PASS", "")

if not user or not passw:
    raise Exception("ED_USER and ED_PASS environment variables must be set")

try:
    creds = requests.get("https://archive.podaac.earthdata.nasa.gov/s3credentials", auth=(user,passw)).json()
except requests.exceptions.RequestException as e:
    raise Exception(f"Failed to get s3 credentials: {e}")

os.environ["AWS_ACCESS_KEY_ID"] = creds["accessKeyId"]
os.environ["AWS_SECRET_ACCESS_KEY"] = creds["secretAccessKey"]
os.environ["AWS_SESSION_TOKEN"] = creds["sessionToken"]
