import requests

URL = "https://api.rugcheck.xyz/v1/tokens/{}/report"

def evaluate(mint: str) -> dict:
    try:
        r = requests.get(URL.format(mint), timeout=10)
        if r.status_code != 200:
            return {"ok": True, "score": 0.0, "dangers": [], "warns": [f"rugcheck http {r.status_code}"]}
        d = r.json()
    except Exception as e:
        return {"ok": True, "score": 0.0, "dangers": [], "warns": [f"rugcheck недоступен: {e}"]}

    dangers = []
    warns = []

    tok = d.get("token") or {}
    if tok.get("mintAuthority"):
        dangers.append("mint authority активен")
    if tok.get("freezeAuthority"):
        dangers.append("freeze authority активен")

    for risk in (d.get("risks") or []):
        level = (risk.get("level") or "").lower()
        name = risk.get("name") or "риск"
        if level == "danger":
            dangers.append(name)
        elif level == "warn":
            warns.append(name)

    score = float(d.get("score_normalised") or 0)
    if score >= 60:
        dangers.append(f"score {score:.0f}")
    elif score >= 30:
        warns.append(f"score {score:.0f}")

    markets = d.get("markets") or []
    lp_val = None
    if markets:
        lp = (markets[0].get("lp") or {}).get("lpLockedPct")
        if lp is not None:
            lp_val = float(lp)
        if lp is not None and float(lp) < 90:
            warns.append("LP заблокирован")

    holders = d.get("topHolders") or []
    top = sum(float(h.get("pct") or 0) for h in holders[:10])
    top1 = float(holders[0].get("pct") or 0) if holders else None
    if top > 40:
        warns.append(f"топ-10 держат {top:.0f}%")

    return {"ok": not dangers, "score": score, "dangers": dangers, "warns": warns,
            "mint_auth": bool(tok.get("mintAuthority")), "freeze_auth": bool(tok.get("freezeAuthority")),
            "lp_locked": lp_val, "top10": top, "top1": top1}