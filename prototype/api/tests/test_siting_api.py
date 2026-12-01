from tests.siting_fixture import PARAMS, result


def _post(client, target="T-90", res=None):
    return client.post("/v1/siting/runs", json={"target_id": target, "params": PARAMS, "result": res or result()})


def test_run_persists_run_and_options(login):
    c = login("raka")
    r = _post(c)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["carbon_source"] == "frl_class"
    assert [o["label"] for o in body["options"]] == ["K", "A", "B", "C"]
    got = c.get(f"/v1/siting/runs/{body['run_id']}").json()
    assert got["computed_by"] == "client"
    assert got["options"][1]["pad"]["type"] == "Polygon"
    assert got["options"][1]["road"]["type"] == "LineString"


def test_delta_vs_conventional_signs(login):
    body = _post(login("raka")).json()
    a = body["options"][1]["delta_vs_conventional"]
    assert a["co2_t"] > 0 and a["cost_rp"] > 0 and 0 < a["debt_pct"] < 1
    assert body["options"][0]["delta_vs_conventional"]["co2_t"] == 0


def test_verifikator_cannot_run_403(login):
    assert _post(login("dewi")).status_code == 403


def test_target_outside_aoi_422(login):
    c = login("raka")
    r = c.post("/v1/targets", json={"aoi": "tst", "lon": 110.0, "lat": -7.1})
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "target_outside_aoi"


def test_create_target_inside_aoi(login):
    r = login("raka").post("/v1/targets", json={"aoi": "tst", "lon": 111.93, "lat": -7.12})
    assert r.status_code == 200
    assert r.json()["id"].startswith("U-")


def test_tampered_result_rejected_422(login):
    res = result()
    res["options"][1]["cost_rp"] = 1.0
    r = _post(login("raka"), res=res)
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "siting_result_invalid"
    assert "cost_components_sum" in r.json()["error"]["failed"]


def test_layers_returns_pmtiles_and_cog_urls(login):
    layers = login("raka").get("/v1/layers?aoi=tst").json()["layers"]
    by_kind = {lyr["kind"]: lyr for lyr in layers}
    assert by_kind["carbon_tc_ha"]["url"].startswith("pmtiles://")
    assert by_kind["carbon_tc_ha"]["legend"]["stops"][0][1] == "#F5F1E3"
    assert by_kind["cost_stack"]["format"] == "cog" and by_kind["cost_stack"]["url"].startswith("http")


def test_zones_at_point(login):
    c = login("raka")
    hits = c.get("/v1/zones/at?aoi=tst&lon=111.865&lat=-7.155").json()["zones"]
    assert [z["kind"] for z in hits] == ["lsd"] and hits[0]["provenance"] == "demo"
    fc = c.get("/v1/zones?aoi=tst&kind=permukiman,lsd").json()
    assert fc["type"] == "FeatureCollection" and len(fc["features"]) == 2


def test_params_include_classes(login):
    p = login("raka").get("/v1/params").json()
    assert any(x["key"] == "harga_karbon_rp_t" for x in p["parameters"])
    assert len(p["carbon_classes"]) == 9
