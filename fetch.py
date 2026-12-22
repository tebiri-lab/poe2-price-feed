#!/usr/bin/env python3
"""poe.ninja PoE2 시세를 받아 prices.json 하나로 묶는다 (표준 라이브러리만 사용)."""
import json, sys, time, datetime, urllib.request, urllib.parse

BASE = "https://poe.ninja/poe2/api/economy"
UA = "poe2-price-feed/1.0 (+https://github.com/tebiri-lab/poe2-price-feed)"
LEAGUE = "Conquerors of Wraeclast"
EXCHANGE = ["Currency", "Fragments", "Abyss", "UncutGems", "LineageSupportGems", "Essences", "SoulCores",
            "Idols", "Runes", "Ritual", "Expedition", "Delirium", "Breach", "Verisium", "Forgemarks"]
STASH = ["UniqueWeapons", "UniqueArmours", "UniqueAccessories", "UniqueFlasks", "UniqueCharms", "UniqueJewels",
         "UniqueSanctumRelics", "UniqueTablets", "PrecursorTablets"]


def get(path, **params):
    url = BASE + path + "?" + urllib.parse.urlencode(params)
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            print(f"  재시도 {attempt + 1}: {path} {params.get('type')} {e}", file=sys.stderr)
            time.sleep(5 * (attempt + 1))
    return None


def rnd(v):
    return float(f"{v:.4g}")


def main(out):
    items, ex_per_div, ok = [], 0.0, 0
    for t in EXCHANGE:
        d = get("/exchange/current/overview", league=LEAGUE, type=t)
        time.sleep(1)
        if not d:
            continue
        core = d.get("core") or {}
        names = {i.get("id"): i.get("name") for i in (core.get("items") or []) + (d.get("items") or [])}
        if not ex_per_div:
            ex_per_div = float((core.get("rates") or {}).get("exalted") or 0)
        n = 0
        for l in d.get("lines") or []:
            name, v = names.get(l.get("id")), l.get("primaryValue")
            if name and isinstance(v, (int, float)) and v > 0:
                items.append({"n": name, "cat": t, "v": rnd(v)})
                n += 1
        ok += n > 0
        print(f"{t}: {n}")
    for t in STASH:
        d = get("/stash/current/item/overview", league=LEAGUE, type=t)
        time.sleep(1)
        if not d:
            continue
        if not ex_per_div:
            ex_per_div = float(((d.get("core") or {}).get("rates") or {}).get("exalted") or 0)
        n = 0
        for l in d.get("lines") or []:
            v = l.get("primaryValue")
            if not l.get("name") or not isinstance(v, (int, float)) or v <= 0:
                continue
            it = {"n": l["name"], "cat": t, "v": rnd(v)}
            if l.get("baseType"):
                it["b"] = l["baseType"]
            if l.get("variant"):
                it["var"] = l["variant"]
            if l.get("listingCount"):
                it["c"] = int(l["listingCount"])
            if l.get("corrupted"):
                it["cor"] = True
            items.append(it)
            n += 1
        ok += n > 0
        print(f"{t}: {n}")
    if ok < 5 or len(items) < 200:
        sys.exit(f"받은 시세가 너무 적어요 ({ok}종류, {len(items)}개). 이전 시세를 그대로 둡니다.")
    feed = {
        "updated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "league": LEAGUE,
        "unit": "divine",
        "exPerDiv": rnd(ex_per_div),
        "source": "poe.ninja",
        "items": items,
    }
    with open(out, "w", encoding="utf-8") as f:
        json.dump(feed, f, ensure_ascii=False, separators=(",", ":"))
    print(f"총 {len(items)}개, 1디바인 = {ex_per_div:.0f}엑잘")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "prices.json")
