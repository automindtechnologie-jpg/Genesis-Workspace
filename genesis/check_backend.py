"""Run only inside the disposable Compose network. Creates synthetic records."""
from uuid import uuid4
import secrets

import httpx


def check():
    if not __debug__:
        raise RuntimeError("Run without -O")
    nonce = uuid4().hex[:10]
    account = {"email": f"sample-{nonce}@example.com", "password": secrets.token_hex(24)}
    with httpx.Client(base_url="http://gotrue:9999", trust_env=False, timeout=20) as auth:
        assert auth.post("/signup", json=account).is_success
        token = auth.post("/token?grant_type=password", json=account).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    with httpx.Client(base_url="http://cloud:8000/api/", trust_env=False,
                      headers=headers, timeout=20) as api:
        assert api.get(f"user/verify/{token}").is_success
        wid = api.get("workspace").json()["data"][0]["workspace_id"]
        root = f"workspace/{wid}"
        tree = api.get(f"{root}/folder", params={"depth": 2}).json()["data"]
        parent = tree["children"][0]["view_id"]

        def post(route, **body):
            response = api.post(f"{root}/{route}", json=body)
            assert response.is_success, response.status_code
            result = response.json()
            assert result["code"] == 0, result.get("code")
            return result.get("data")

        note = post("page-view", parent_view_id=parent, name="Example", layout=0)
        grid = post("page-view", parent_view_id=parent, name="Tasks", layout=1)
        assert "database_id" not in note
        doc, db = note["view_id"], grid["database_id"]
        assert grid["view_id"] != db
        fields = api.get(f"{root}/database/{db}/fields").json()["data"]
        types = {field["field_type"]: field["field_type_id"] for field in fields}
        assert types["RichText"] == 0 and types["Checkbox"] == 5
        post(f"page-view/{doc}/favorite", is_favorite=True)
        assert doc in api.get(f"{root}/favorite").text
        route = f"page-view/{doc}/database-view"
        body = dict(database_id=db, parent_view_id=doc, layout=1, embedded=True)
        for override in ({"parent_view_id": parent}, {"embedded": False},
                         {"database_id": None}):
            response = api.post(f"{root}/{route}", json=body | override)
            assert response.status_code == 400 or (
                response.is_success and response.json()["code"] != 0
            )
        views = [post(route, **(body | {"layout": n, "name": f"View {n}"}))
                 for n in (1, 2, 3)]
        assert len({v["view_id"] for v in views}) == 3
        assert all(v["database_id"] == db for v in views)
        assert post(f"page-view/{grid['view_id']}/database-view",
                    layout=1, name="Standard") is None
        print("PASS page, database, fields, favorites, 3 invalid and 3 linked views, legacy view")


if __name__ == "__main__":
    check()
