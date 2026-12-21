"""Live end-to-end HTTP smoke check against running local frontend & backend servers."""
import json
import urllib.request


def req(url, method="GET", data=None, token=None):
    headers = {"Content-Type": "application/json"} if data else {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = json.dumps(data).encode() if data else None
    r = urllib.request.Request(url, data=body, headers=headers, method=method)
    with urllib.request.urlopen(r, timeout=20) as resp:
        return resp.status, resp.headers.get("Content-Type", ""), resp.read()


def main():
    print("FRONTEND /:", req("http://127.0.0.1:5173/")[0])
    print("HERO IMG:", req("http://127.0.0.1:5173/assets/hero-sustainability.jpg")[0])
    print("REFURB BEFORE:", req("http://127.0.0.1:5173/assets/refurb-before.jpg")[0])
    print("REFURB AFTER:", req("http://127.0.0.1:5173/assets/refurb-after.jpg")[0])
    print("PROXY API HEALTH:", req("http://127.0.0.1:5173/api/audit/health/")[2].decode())

    pub = json.loads(req("http://127.0.0.1:8000/api/analytics/public-overview/")[2].decode())
    print("PUBLIC OVERVIEW:", json.dumps(pub))

    admin_tok = None
    for email, pw in [
        ("admin@lifecycle.local", "LifecycleAdmin!2026"),
        ("orgadmin@lifecycle.local", "OrgAdmin!2026"),
        ("engineer@lifecycle.local", "Engineer!2026"),
        ("sustainability@lifecycle.local", "Sustain!2026"),
        ("owner@lifecycle.local", "Owner!2026"),
    ]:
        _, _, raw = req("http://127.0.0.1:8000/api/auth/login/", "POST", {"email": email, "password": pw})
        tok = json.loads(raw.decode())["access"]
        dash = json.loads(req("http://127.0.0.1:8000/api/analytics/dashboard/", token=tok)[2].decode())
        print(f"ROLE {dash['role']}: OK | keys={list(dash.keys())[:4]}")
        if email == "admin@lifecycle.local":
            admin_tok = tok

    prods = json.loads(req("http://127.0.0.1:8000/api/products/items/?page_size=1", token=admin_tok)[2].decode())
    pid = prods["results"][0]["id"]
    st, ct, _ = req(f"http://127.0.0.1:8000/api/products/items/{pid}/qrcode/", token=admin_tok)
    print("QR CODE:", st, ct)

    st, ct, sim_raw = req(
        "http://127.0.0.1:8000/api/intelligence/simulate/",
        "POST",
        {"category": "Laptops", "age_months": 28, "repair_count": 1, "component_condition_avg": 72},
        token=admin_tok,
    )
    sim = json.loads(sim_raw.decode())
    print("LIVE ML SIM:", st, f"RUL={sim['predicted_remaining_useful_life_months']} mo", f"risk={sim['failure_risk_level']}")

    st, ct, pdf_raw = req(
        "http://127.0.0.1:8000/api/analytics/reports/generate/",
        "POST",
        {"report_type": "LIFECYCLE_SUMMARY", "file_format": "PDF"},
        token=admin_tok,
    )
    print("PDF EXPORT:", st, ct, len(pdf_raw), "bytes, header=", pdf_raw[:5])


if __name__ == "__main__":
    main()
