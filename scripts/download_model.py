import hashlib
import urllib.request
import zipfile
from pathlib import Path

URL = "https://github.com/vardhan0666/ticket-router/releases/download/model-v1.0.0/ticketrouter-model-v1.zip"
EXPECTED_SHA256 = "a0b6baf9a74763d3fedc2b4dca96c8584332887e3d34653a1461fd614f2cc562"

archive = Path("/tmp/ticketrouter-model-v1.zip")
model_dir = Path("/app/models")
model_dir.mkdir(parents=True, exist_ok=True)

request = urllib.request.Request(URL, headers={"User-Agent": "TicketRouter-Render-Build"})

print("Downloading production model...")
with urllib.request.urlopen(request, timeout=180) as response:
    archive.write_bytes(response.read())

actual_sha256 = hashlib.sha256(archive.read_bytes()).hexdigest()
if actual_sha256 != EXPECTED_SHA256:
    raise RuntimeError(f"Model checksum mismatch: {actual_sha256}")

print("Model checksum verified.")

required_files = {"config.json", "model.pt", "featurizer.json"}

with zipfile.ZipFile(archive, "r") as z:
    names = set(z.namelist())
    if names != required_files:
        raise RuntimeError(f"Unexpected model archive contents: {sorted(names)}")
    for name in required_files:
        (model_dir / name).write_bytes(z.read(name))

print("Production model installed successfully:")
for path in sorted(model_dir.iterdir()):
    print(f"{path.name}: {path.stat().st_size:,} bytes")
