import requests


def test_memoize_via_uwsgi_http():
    r1 = requests.get("http://localhost:8080/add", params={"a": 1, "b": 2}, timeout=5)
    assert r1.status_code == 200
    body1 = r1.json()
    assert body1["value"] == 3
    ts1 = body1["ts"]

    # キャッシュヒット
    r2 = requests.get("http://localhost:8080/add", params={"a": 1, "b": 2}, timeout=5)
    assert r2.status_code == 200
    body2 = r2.json()
    assert body2["value"] == 3
    assert body2["ts"] == ts1

    # TTL経過後キャッシュミス
    import time as _t
    _t.sleep(2.1)
    r3 = requests.get("http://localhost:8080/add", params={"a": 1, "b": 2}, timeout=5)
    assert r3.status_code == 200
    body3 = r3.json()
    assert body3["value"] == 3
    assert body3["ts"] > ts1

def test_delete_behaviour():
    
    r1 = requests.get("http://localhost:8080/add", params={"a": 10, "b": 20}, timeout=5)
    assert r1.status_code == 200
    assert r1.json()["from_cache"] is False

    # キャッシュヒット
    r2 = requests.get("http://localhost:8080/add", params={"a": 10, "b": 20}, timeout=5)
    assert r2.status_code == 200
    assert r2.json()["from_cache"] is True

    # 削除
    import uwsgi
    
    key = "wsgi.add:( (10, 20), () )".replace(" ", "")
    uwsgi.cache_del(key)

    # キャッシュミス
    r3 = requests.get("http://localhost:8080/add", params={"a": 10, "b": 20}, timeout=5)
    assert r3.status_code == 200
    assert r3.json()["from_cache"] is False


def test_cas_json_insert_then_update():
    @memoize(ttl=1)
    def adder(a: int, b: int) -> int:
        return a + b

    # 未キャッシュ
    assert adder(1, 2) == 3
    # 同一引数 → キャッシュから
    assert adder(1, 2) == 3


