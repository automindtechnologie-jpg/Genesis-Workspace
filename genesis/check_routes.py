"""Static route contract for the Genesis Workspace POC. Python 3.10+, stdlib."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = """GET /
GET /{}/folder
GET /{}/page-view/{}
PATCH /{}/page-view/{}
POST /{}/page-view
POST /{}/page-view/{}/append-block
POST /{}/page-view/{}/move
POST /{}/page-view/{}/duplicate
POST /{}/page-view/{}/database-view
POST /{}/page-view/{}/move-to-trash
POST /{}/page-view/{}/restore-from-trash
POST /{}/page-view/{}/favorite
GET /{}/favorite
GET /{}/trash
DELETE /{}/trash/{}
GET /{}/database
GET /{}/database/{}/fields
POST /{}/database/{}/fields
GET /{}/database/{}/row
POST /{}/database/{}/row
GET /{}/database/{}/row/detail
GET /v1/{}/collab/{}
POST /v1/{}/collab/{}/web-update"""
FILES = """GET /{}/blobs
GET /{}/v1/blob/{}/{}
PUT /{}/v1/blob/{}"""

def check(module, expected):
    source = (ROOT / "src" / "api" / (module + ".rs")).read_text()
    assert f'web::scope("/api/{module}")' in source
    actual = set()
    for path, body in re.findall(r'web::resource\("([^"]*)"\)(.*?)(?=web::resource|\n\})', source, re.S):
        path = re.sub(r"\{[^}]+\}", "{}", path) or "/"
        for verb in re.findall(r"\.route\(web::(\w+)\(", body):
            actual.add(f"{verb.upper()} {path}")
    missing = set(expected.splitlines()) - actual
    if missing:
        raise RuntimeError(f"{module} missing {sorted(missing)}")
    print(f"PASS {module} {len(expected.splitlines())} HTTP method/path pairs")

if __name__ == "__main__":
    check("workspace", WORKSPACE)
    check("file_storage", FILES)
