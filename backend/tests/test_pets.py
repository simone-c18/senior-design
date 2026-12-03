import struct
import zlib

from tests.conftest import assert_error

API = "/api/v1"


def _png() -> bytes:
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\x00\xff\x00\x00")) + chunk(b"IEND", b""))


def test_list_pets(client):
    pets = client.get(f"{API}/pets").json()
    assert [p["name"] for p in pets] == ["Miso", "Tofu"]
    assert [p["is_monitored"] for p in pets] == [True, False]


def test_create_update_monitor_delete(client):
    r = client.post(f"{API}/pets", json={"name": " Mochi ", "birthday": "2024-05-01", "coat_color": "Calico"})
    assert r.status_code == 201
    mochi = r.json()
    assert mochi["name"] == "Mochi" and mochi["is_monitored"] is False  # not the first pet

    r = client.patch(f"{API}/pets/{mochi['pet_id']}", json={"is_monitored": True, "coat_color": "Tortie"})
    assert r.json()["is_monitored"] is True and r.json()["coat_color"] == "Tortie"
    monitored = [p["name"] for p in client.get(f"{API}/pets").json() if p["is_monitored"]]
    assert monitored == ["Mochi"]

    assert client.delete(f"{API}/pets/{mochi['pet_id']}").status_code == 204
    assert "Mochi" not in [p["name"] for p in client.get(f"{API}/pets").json()]
    assert_error(client.get(f"{API}/pets/{mochi['pet_id']}"), 404)


def test_create_pet_validation(client):
    assert_error(client.post(f"{API}/pets", json={"name": ""}), 422)
    assert_error(client.post(f"{API}/pets", json={"name": "A", "birthday": "2999-01-01"}), 422)
    assert_error(client.post(f"{API}/pets", json={"name": "A", "unknown": 1}), 422)
    assert_error(client.patch(f"{API}/pets/1", json={"name": None}), 422)


def test_other_users_pets_are_hidden(make_client):
    c = make_client(allow_multiple_users=True)
    c.post(f"{API}/auth/register", json={"username": "neighbor"})
    assert_error(c.get(f"{API}/pets/1"), 404)
    assert_error(c.get(f"{API}/activity/sessions", params={"pet_id": 1}), 404)
    r = c.post(f"{API}/pets", json={"name": "Solo"})
    assert r.json()["is_monitored"] is True  # first pet defaults to monitored


def test_photo_upload(client):
    assert_error(client.get(f"{API}/pets/1/photo"), 404)
    png = _png()
    r = client.post(f"{API}/pets/1/photo", files={"file": ("cat.png", png, "image/png")})
    assert r.status_code == 200
    assert r.json()["photo_url"] == "/api/v1/pets/1/photo"
    got = client.get(f"{API}/pets/1/photo")
    assert got.status_code == 200 and got.headers["content-type"] == "image/png" and got.content == png


def test_photo_rejects_bad_type_and_size(client):
    assert_error(client.post(f"{API}/pets/1/photo", files={"file": ("x.gif", b"GIF89a....", "image/gif")}),
                 415, "unsupported_media_type")
    big = b"\xff\xd8\xff" + b"0" * (5 * 1024 * 1024)
    assert_error(client.post(f"{API}/pets/1/photo", files={"file": ("x.jpg", big, "image/jpeg")}),
                 413, "payload_too_large")
