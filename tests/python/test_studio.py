"""Tduc Studio (spec section 10): auth, overview, test lab, draft validation."""
import base64
import io
import os

import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

os.environ.setdefault("GEMINI_API_KEY", "test-key")
os.environ.setdefault("APP_ACCESS_TOKEN", "test-token-abcdefghijklmnop")
os.environ.setdefault("DATA_DIR", "/tmp/tduc-test-generated")

import app as appmod  # noqa: E402

PW = "studio-secret-0123456789"
ADMIN = {"Authorization": "Bearer " + PW}


def _data_url(color, size=(400, 500), fmt="JPEG"):
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, fmt)
    mime = "image/jpeg" if fmt == "JPEG" else "image/png"
    return f"data:{mime};base64," + base64.b64encode(buf.getvalue()).decode()


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setattr(appmod, "STUDIO_TOKEN", PW)
    monkeypatch.setattr(appmod, "user_store", appmod.vip.VipStore(tmp_path))
    monkeypatch.setattr(appmod, "USER_ALLOWLIST_ENFORCE", False)
    appmod._studio_fails.clear()
    appmod._times.clear()
    appmod._in_flight = 0
    return TestClient(appmod.app)


def test_studio_disabled_without_token(monkeypatch):
    monkeypatch.setattr(appmod, "STUDIO_TOKEN", "")
    r = TestClient(appmod.app).get("/studio/api/overview", headers=ADMIN)
    assert r.status_code == 503 and r.json()["error"]["code"] == "studio_disabled"


def test_page_has_no_secret_and_strict_headers(client):
    r = client.get("/studio")
    assert r.status_code == 200 and PW not in r.text and "Tduc Studio" in r.text
    assert r.headers["x-frame-options"] == "DENY" and "frame-ancestors 'none'" in r.headers["content-security-policy"]


def test_wrong_password_then_lockout(client):
    for _ in range(10):
        assert client.get("/studio/api/overview", headers={"Authorization": "Bearer nope"}).status_code == 401
    r = client.get("/studio/api/overview", headers=ADMIN)
    assert r.status_code == 429 and r.json()["error"]["code"] == "studio_locked"


def test_overview_counts(client):
    ov = client.get("/studio/api/overview", headers=ADMIN).json()
    assert all(ov["photobooth"][n] >= 30 for n in "1234")
    assert ov["photoboothTotal"] >= 120
    assert any(g["id"] == "group_camera" for g in ov["groups"])


def test_lab_compose_three_photos_in_order(client):
    colours = [(230, 20, 20), (20, 200, 20), (20, 20, 230)]
    r = client.post("/studio/api/test", headers=ADMIN,
                    json={"mode": "compose", "presetId": "tduc_t_korea_3r", "images": [_data_url(c) for c in colours]})
    assert r.status_code == 200 and r.headers["content-type"] == "image/png"
    import json
    slots = json.load(open("assets/filters/render-presets.json"))["presets"]["tduc_t_korea_3r"]["slots"]
    with Image.open(io.BytesIO(r.content)) as im:
        rgb = im.convert("RGB")
        for (x, y, w, h), c in zip(slots, colours):
            got = rgb.getpixel((x + w // 2, y + h // 2))
            assert max(range(3), key=lambda i: got[i]) == max(range(3), key=lambda i: c[i])


def test_lab_local_camera_filter(client):
    r = client.post("/studio/api/test", headers=ADMIN,
                    json={"mode": "filter", "effectId": "tduc_cam_vhs", "images": [_data_url((120, 90, 200))]})
    assert r.status_code == 200 and r.content[:8] == b"\x89PNG\r\n\x1a\n"


def test_lab_rejects_non_image(client):
    r = client.post("/studio/api/test", headers=ADMIN,
                    json={"mode": "filter", "effectId": "tduc_cam_vhs", "images": ["data:image/png;base64,aGVsbG8="]})
    assert r.status_code == 415


def _overlay(size, slots, cover_first=False):
    im = Image.new("RGBA", size, (30, 30, 30, 255))
    d = ImageDraw.Draw(im)
    for i, (x, y, w, h) in enumerate(slots):
        if not (cover_first and i == 0):
            d.rectangle((x, y, x + w - 1, y + h - 1), fill=(0, 0, 0, 0))
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def test_draft_valid_package(client):
    slots = [[60, 230, 425, 800], [515, 230, 425, 800]]
    r = client.post("/studio/api/draft", headers=ADMIN,
                    json={"id": "tduc_draft_test_2s", "name": "Thử 2 ảnh", "slots": slots, "overlay": _overlay((1000, 1250), slots)})
    body = r.json()
    assert r.status_code == 200 and body["ok"], body
    assert body["manifest"]["tduc_draft_test_2s"]["kind"] == "photobooth"
    assert body["preview"].startswith("data:image/png;base64,")


def test_draft_catches_opaque_slot_overlap_and_duplicate_id(client):
    slots = [[60, 230, 425, 800], [400, 230, 425, 800]]
    r = client.post("/studio/api/draft", headers=ADMIN,
                    json={"id": "tduc_t_korea_2s", "name": "x", "slots": slots, "overlay": _overlay((1000, 1250), slots, cover_first=True)})
    errs = " ".join(r.json()["errors"])
    assert not r.json()["ok"]
    assert "đã tồn tại" in errs and "chồng" in errs and "trong suốt" in errs


def test_users_crud_and_enforcement(client, monkeypatch):
    from backend import net

    AUTH = {"Authorization": "Bearer " + os.environ["APP_ACCESS_TOKEN"]}
    IMG = "https://firebasestorage.googleapis.com/v0/b/x/o/photo.jpg?alt=media"
    buf = io.BytesIO()
    Image.new("RGB", (400, 500), (80, 160, 200)).save(buf, format="JPEG")
    jpg = buf.getvalue()

    class _FakeUrl:
        url, host, path, query, addresses = IMG, "firebasestorage.googleapis.com", "/", "", ("1.1.1.1",)

    monkeypatch.setattr(net, "validate_input_url", lambda url, hosts, timeout=3: _FakeUrl())
    monkeypatch.setattr(net, "download_image", lambda url, **k: (jpg, "image/jpeg"))

    # Empty allowlist is not enforced by default.
    r0 = client.get("/studio/api/users", headers=ADMIN).json()
    assert r0["count"] == 0 and r0["enforced"] is False

    # Invalid username and invalid date are rejected.
    assert client.post("/studio/api/users", headers=ADMIN, json={"action": "add", "username": "a"}).status_code == 400
    assert client.post("/studio/api/users", headers=ADMIN,
                       json={"action": "add", "username": "alice_1", "expiresAt": "12/31/2099"}).status_code == 400

    # Add an active user and an expired user.
    r_add = client.post("/studio/api/users", headers=ADMIN,
                        json={"action": "add", "username": "@Alice_1", "note": "Khách 1", "expiresAt": "2099-12-31"})
    assert r_add.status_code == 200 and r_add.json()["enforced"] is True
    client.post("/studio/api/users", headers=ADMIN,
                json={"action": "add", "username": "expired_user", "expiresAt": "2020-01-01"})

    listing = client.get("/studio/api/users", headers=ADMIN).json()
    assert listing["count"] == 2 and listing["activeCount"] == 1

    # Check endpoint reflects active vs expired vs unknown.
    assert client.get("/v1/users/check?username=alice_1", headers=AUTH).json()["allowed"] is True
    assert client.get("/v1/users/check?username=expired_user", headers=AUTH).json()["allowed"] is False
    assert client.get("/v1/users/check?username=stranger", headers=AUTH).json()["allowed"] is False

    # Image endpoints reject missing/unlisted/expired usernames with 403 user_not_allowed, and allow alice_1.
    body = {"presetId": "tduc_t_korea_2s", "imageUrls": [IMG, IMG]}
    assert client.post("/v1/images/compose", headers=AUTH, json=body).status_code == 403
    assert client.post("/v1/images/compose", headers={**AUTH, "X-Username": "expired_user"}, json=body).status_code == 403
    ok = client.post("/v1/images/compose", headers={**AUTH, "X-Username": "alice_1"}, json=body)
    assert ok.status_code == 200, ok.text

    # Remove user.
    after = client.post("/studio/api/users", headers=ADMIN, json={"action": "remove", "username": "alice_1"}).json()
    assert after["activeCount"] == 0 and after["count"] == 1


def test_users_cloudflare_kv_sync_and_env_protection(tmp_path):
    import json
    kv_mem = {}
    acct = "a" * 32

    def fake_cf(self, method, path, body=None, ctype="application/json", timeout=8.0):
        if method == "GET" and path.startswith("/storage/kv/namespaces"):
            if "/values/" in path:
                return (200, kv_mem["val"]) if "val" in kv_mem else (404, b'{"success":false}')
            return 200, b'{"result":[]}'
        if method == "POST" and path == "/storage/kv/namespaces":
            return 200, b'{"result":{"id":"ns-123"}}'
        if method == "PUT" and "/values/" in path:
            kv_mem["val"] = body
            return 200, b'{"success":true}'
        raise AssertionError((method, path))

    s1 = appmod.vip.VipStore(tmp_path / "d1", cf_account_id=acct, cf_token="tok", env_usernames="owner_1")
    s1._cf_req = fake_cf.__get__(s1, appmod.vip.VipStore)
    res = s1.add("guest_2", note="KV test", expires_at="2099-01-01")
    assert res["storage"] == "cloudflare_kv" and res["activeCount"] == 2
    assert "guest_2" in json.loads(kv_mem["val"].decode())["users"][0]["username"] or len(json.loads(kv_mem["val"])) > 0

    with pytest.raises(appmod.vip.VipError) as exc:
        s1.remove("owner_1")
    assert exc.value.code == "env_protected"

    # Fresh instance with empty local dir restores from Cloudflare KV.
    s2 = appmod.vip.VipStore(tmp_path / "d2", cf_account_id=acct, cf_token="tok")
    s2._cf_req = fake_cf.__get__(s2, appmod.vip.VipStore)
    assert s2.check("guest_2")["vip"] is True
