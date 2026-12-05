import requests
u = "https://api.geckoterminal.com/api/v2/search/pools?query=not&network=ton"
for h in ({"Accept": "application/json"}, {"Accept": "application/json;version=20230302"},
          {}, {"User-Agent": "Mozilla/5.0"}):
    try:
        r = requests.get(u, headers=h, timeout=8)
        print(h, r.status_code, len(r.text), r.text[:120].replace("\n", " "))
    except Exception as e:
        print(h, "ERR", type(e).__name__, e)
