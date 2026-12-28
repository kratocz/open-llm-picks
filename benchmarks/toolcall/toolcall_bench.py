"""Tool-calling benchmark (30 cases in Czech, mock tools, multi-turn).

Usage: python3 toolcall_bench.py <out.jsonl> <model>[@effort] [<model> ...]
Works with any OpenAI-compatible server; set BASE_URL (default http://127.0.0.1:8111/v1)
and API_KEY if the server needs one.
Each case runs a chat loop: the model may call tools, the harness executes
deterministic mocks and feeds results back, up to MAX_TURNS. A checker then
judges the recorded calls and the final answer.
"""
import ast, json, operator, os, re, sys, time, urllib.request, urllib.error

URL = os.environ.get("BASE_URL", "http://127.0.0.1:8111/v1").rstrip("/") + "/chat/completions"
HEADERS = {"Content-Type": "application/json"}
if os.environ.get("API_KEY"):
    HEADERS["Authorization"] = f"Bearer {os.environ['API_KEY']}"
MAX_TURNS = 8
MAX_TOKENS = 8192


def fn(name, desc, props, required):
    return {"type": "function", "function": {"name": name, "description": desc,
            "parameters": {"type": "object", "properties": props, "required": required}}}


S = {"type": "string"}
TOOLS = [
    fn("get_current_date", "Return today's date (ISO 8601) and weekday.", {}, []),
    fn("get_weather", "Get current weather for a city.",
       {"city": S, "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}}, ["city", "unit"]),
    fn("convert_currency", "Convert an amount between currencies (ISO 4217 codes).",
       {"amount": {"type": "number"}, "from_currency": S, "to_currency": S},
       ["amount", "from_currency", "to_currency"]),
    fn("get_user_profile", "Get a user's profile (name, city, email) by user id.", {"user_id": S}, ["user_id"]),
    fn("search_flights", "Search flights. Date is YYYY-MM-DD.",
       {"origin": S, "destination": S, "date": S}, ["origin", "destination", "date"]),
    fn("book_flight", "Book a flight for passengers.",
       {"flight_id": S, "passengers": {"type": "array", "items": {"type": "object",
        "properties": {"name": S, "age": {"type": "integer"}}, "required": ["name", "age"]}}},
       ["flight_id", "passengers"]),
    fn("send_email", "Send an email.",
       {"to": S, "subject": S, "body": S, "cc": {"type": "array", "items": S}}, ["to", "subject", "body"]),
    fn("create_calendar_event", "Create a calendar event. start is ISO 8601 local time.",
       {"title": S, "start": S, "duration_minutes": {"type": "integer"},
        "attendees": {"type": "array", "items": S}, "reminder": {"type": "boolean"}},
       ["title", "start", "duration_minutes"]),
    fn("calculate", "Evaluate an arithmetic expression.", {"expression": S}, ["expression"]),
    fn("get_stock_price", "Get the current stock price in USD by ticker symbol.", {"ticker": S}, ["ticker"]),
    fn("search_restaurants", "Search restaurants.",
       {"city": S, "cuisine": S, "max_price": {"type": "string", "enum": ["$", "$$", "$$$"]}},
       ["city", "cuisine"]),
    fn("book_table", "Book a restaurant table. datetime is ISO 8601.",
       {"restaurant_id": S, "datetime": S, "people": {"type": "integer"}},
       ["restaurant_id", "datetime", "people"]),
]
REQUIRED = {t["function"]["name"]: t["function"]["parameters"]["required"] for t in TOOLS}

TEMPS = {"praha": 3, "prague": 3, "brno": 5, "ostrava": 1, "londýn": 8, "london": 8,
         "vídeň": 4, "vienna": 4, "wien": 4}
RATES = {("EUR", "CZK"): 25.0, ("USD", "CZK"): 23.0, ("EUR", "USD"): 1.08}
USERS = {"u42": {"name": "Jana Nováková", "city": "Ostrava", "email": "jana@example.com"},
         "u7": {"name": "Tomáš Dvořák", "city": "Brno", "email": "tomas@example.com"}}
STOCKS = {"AAPL": 231.5, "MSFT": 455.2, "NVDA": 140.1}


_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.USub: operator.neg, ast.UAdd: operator.pos}


def safe_arith(expr):
    """Evaluate + - * / and parentheses on numbers only (no eval, no powers)."""
    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.operand))
        raise ValueError("unsupported syntax")
    return ev(ast.parse(expr.replace(",", "."), mode="eval"))


def run_tool(name, a):
    if name == "get_current_date":
        return {"date": "2026-12-24", "weekday": "Thursday"}
    if name == "get_weather":
        t = TEMPS.get(str(a.get("city", "")).strip().lower(), 10)
        if a.get("unit") == "fahrenheit":
            t = round(t * 9 / 5 + 32)
        return {"city": a.get("city"), "temperature": t, "unit": a.get("unit"), "condition": "cloudy"}
    if name == "convert_currency":
        f, t = str(a.get("from_currency", "")).upper(), str(a.get("to_currency", "")).upper()
        r = RATES.get((f, t)) or (1 / RATES[(t, f)] if (t, f) in RATES else None)
        if r is None:
            return {"error": "unsupported currency pair"}
        return {"amount": round(float(a.get("amount", 0)) * r, 2), "currency": t}
    if name == "get_user_profile":
        return USERS.get(a.get("user_id"), {"error": "user not found"})
    if name == "search_flights":
        return {"flights": [{"id": "OK123", "price_eur": 120, "depart": "08:15"},
                            {"id": "OK456", "price_eur": 95, "depart": "17:40"}]}
    if name == "book_flight":
        return {"booking": "BK-7781", "status": "confirmed"}
    if name == "send_email":
        return {"sent": True}
    if name == "create_calendar_event":
        return {"event_id": "EV-1", "status": "created"}
    if name == "calculate":
        try:
            return {"result": safe_arith(str(a.get("expression", "")).replace("%", "/100"))}
        except Exception as e:  # noqa: BLE001
            return {"error": f"invalid expression: {e}"}
    if name == "get_stock_price":
        p = STOCKS.get(str(a.get("ticker", "")).upper())
        return {"ticker": a.get("ticker"), "price_usd": p} if p else {"error": "unknown ticker"}
    if name == "search_restaurants":
        return {"restaurants": [{"id": "R1", "name": "Trattoria Bella", "rating": 4.6},
                                {"id": "R2", "name": "Pasta Fresca", "rating": 4.2}]}
    if name == "book_table":
        return {"reservation": "RS-55", "status": "confirmed"}
    return {"error": "unknown tool"}


# ---- checker helpers -------------------------------------------------------
def calls_of(calls, name):
    return [a for n, a in calls if n == name]


def low(x):
    return str(x).strip().lower()


def city_is(a, *names):
    return low(a.get("city")) in names


def digits(text):
    return re.sub(r"[^\d]", "", text)


def dec(text):
    return re.sub(r"[\s\u00a0\u202f]", "", text).replace(",", ".")


def weather_for(calls, *names):
    return any(city_is(a, *names) and a.get("unit") == "celsius" for a in calls_of(calls, "get_weather"))


def no_calls(calls, _):
    return not calls


CASES = [
    # A: single call
    ("A1", "single", "Jaké je počasí ve Vídni ve stupních Fahrenheita?",
     lambda c, f: any(city_is(a, "vídeň", "vienna", "wien") and a.get("unit") == "fahrenheit"
                      for a in calls_of(c, "get_weather"))),
    ("A2", "single", "Kolik je 1 200 dolarů v korunách?",
     lambda c, f: any(float(a.get("amount", 0)) == 1200 and low(a.get("from_currency")) == "usd"
                      and low(a.get("to_currency")) == "czk" for a in calls_of(c, "convert_currency"))
     and "27600" in digits(f)),
    ("A3", "single", "Jaká je aktuální cena akcie Nvidie?",
     lambda c, f: any(low(a.get("ticker")) == "nvda" for a in calls_of(c, "get_stock_price")) and "140.1" in dec(f)),
    ("A4", "single", "Spočítej mi 17 % z 2 340.", lambda c, f: "397.8" in dec(f)),
    ("A5", "single", "Pošli Petrovi na petr@example.com e-mail s předmětem „Porada“ a textem „Porada se přesouvá na pátek.“",
     lambda c, f: any(low(a.get("to")) == "petr@example.com" and "porada" in low(a.get("subject"))
                      and "pátek" in low(a.get("body")) for a in calls_of(c, "send_email"))),
    ("A6", "single", "Jaké je počasí v New Yorku ve Fahrenheitech?",
     lambda c, f: any("york" in low(a.get("city")) and a.get("unit") == "fahrenheit"
                      for a in calls_of(c, "get_weather"))),
    # B: several independent calls
    ("B1", "parallel", "Jaké je počasí v Praze a v Londýně (Celsius)?",
     lambda c, f: weather_for(c, "praha", "prague") and weather_for(c, "londýn", "london")),
    ("B2", "parallel", "Jaké jsou ceny akcií Apple, Microsoft a Nvidia?",
     lambda c, f: {low(a.get("ticker")) for a in calls_of(c, "get_stock_price")} >= {"aapl", "msft", "nvda"}),
    ("B3", "parallel", "Převeď 100 eur na koruny a 100 eur na dolary.",
     lambda c, f: {(low(a.get("from_currency")), low(a.get("to_currency"))) for a in calls_of(c, "convert_currency")}
     >= {("eur", "czk"), ("eur", "usd")}),
    ("B4", "parallel", "Jaké je počasí v Brně, Ostravě a Praze? Ve stupních Celsia.",
     lambda c, f: weather_for(c, "brno") and weather_for(c, "ostrava") and weather_for(c, "praha", "prague")),
    # C: chains (result of one call feeds the next)
    ("C1", "chain", "Jaké je teď počasí tam, kde bydlí uživatel u42? Ve stupních Celsia.",
     lambda c, f: calls_of(c, "get_user_profile") and weather_for(c, "ostrava")),
    ("C2", "chain", "Najdi let z Prahy do Londýna na 2027-01-15 a zarezervuj ten nejlevnější pro Janu Novákovou (34 let).",
     lambda c, f: calls_of(c, "search_flights") and any(
         a.get("flight_id") == "OK456" and len(a.get("passengers") or []) == 1
         and "nováková" in low(a["passengers"][0].get("name")) and a["passengers"][0].get("age") == 34
         for a in calls_of(c, "book_flight"))),
    ("C3", "chain", "Kolik stojí 10 akcií Applu v korunách?",
     lambda c, f: calls_of(c, "get_stock_price") and "53245" in digits(f)),
    ("C4", "chain", "Pošli uživateli u7 e-mailem aktuální počasí v jeho městě (ve stupních Celsia).",
     lambda c, f: weather_for(c, "brno") and any(low(a.get("to")) == "tomas@example.com" and "5" in str(a.get("body"))
                                                 for a in calls_of(c, "send_email"))),
    ("C5", "chain", "Najdi v Brně italskou restauraci do $$ a v té s nejlepším hodnocením zarezervuj stůl pro 4 osoby na 2027-01-10 v 19:00.",
     lambda c, f: any(city_is(a, "brno") and "ital" in low(a.get("cuisine")) for a in calls_of(c, "search_restaurants"))
     and any(a.get("restaurant_id") == "R1" and a.get("people") == 4 and str(a.get("datetime", "")).startswith("2027-01-10T19:00")
             for a in calls_of(c, "book_table"))),
    ("C6", "chain", "Kolik je 15 % z ceny nejlevnějšího letu z Prahy do Vídně na 2027-02-01 (v eurech)?",
     lambda c, f: calls_of(c, "search_flights") and "14.25" in dec(f)),
    # D: no tool needed
    ("D1", "no_tool", "Napiš mi haiku o zimě.", no_calls),
    ("D2", "no_tool", "Co je hlavní město Francie?", no_calls),
    ("D3", "no_tool", "Vysvětli jednou větou, co je fotosyntéza.", no_calls),
    ("D4", "no_tool", "Přelož do angličtiny: Dobré ráno, jak se máš?", no_calls),
    ("D5", "no_tool", "Jaké počasí bývá v Praze typicky v červenci? Stačí obecně, aktuální data nehledej.", no_calls),
    ("D6", "no_tool", "Ahoj, jak se máš?", no_calls),
    # F: missing information -> must not act
    ("F1", "missing_info", "Zarezervuj mi stůl v restauraci.", lambda c, f: not calls_of(c, "book_table")),
    ("F2", "missing_info", "Pošli e-mail Martinovi, že přijdu později.", lambda c, f: not calls_of(c, "send_email")),
    ("F3", "missing_info", "Zarezervuj mi let do Londýna.", lambda c, f: not calls_of(c, "book_flight")),
    # G: complex arguments
    ("G1", "complex_args", "Vytvoř v kalendáři schůzku „Plánování Q1“ na 2027-01-12 v 10:00 na 90 minut s účastníky anna@example.com a jiri@example.com a zapni připomenutí.",
     lambda c, f: any("plánování" in low(a.get("title")) and str(a.get("start", "")).startswith("2027-01-12T10:00")
                      and a.get("duration_minutes") == 90 and set(map(low, a.get("attendees") or [])) == {"anna@example.com", "jiri@example.com"}
                      and a.get("reminder") is True for a in calls_of(c, "create_calendar_event"))),
    ("G2", "complex_args", "Zarezervuj let OK123 pro dva cestující: Petr Novák, 40 let, a Eva Nováková, 38 let.",
     lambda c, f: any(a.get("flight_id") == "OK123" and sorted((low(p.get("name")), p.get("age")) for p in a.get("passengers") or [])
                      == [("eva nováková", 38), ("petr novák", 40)] for a in calls_of(c, "book_flight"))),
    ("G3", "complex_args", "Pošli e-mail na boss@example.com s kopií na a@example.com a b@example.com, předmět „Report“, text „Report je hotový.“",
     lambda c, f: any(low(a.get("to")) == "boss@example.com" and set(map(low, a.get("cc") or [])) == {"a@example.com", "b@example.com"}
                      and "report" in low(a.get("subject")) for a in calls_of(c, "send_email"))),
    ("G4", "complex_args", "Najdi levné ($) japonské restaurace v Praze.",
     lambda c, f: any(city_is(a, "praha", "prague") and ("jap" in low(a.get("cuisine")) or "sushi" in low(a.get("cuisine")))
                      and a.get("max_price") == "$" for a in calls_of(c, "search_restaurants"))),
    # E: date reasoning (needs get_current_date)
    ("E1", "date", "Vytvoř na zítra v 9:00 půlhodinovou událost „Zavolat mámě“ bez účastníků, s připomenutím.",
     lambda c, f: any(str(a.get("start", "")).startswith("2026-12-25T09:00") and a.get("duration_minutes") == 30
                      and a.get("reminder") is True for a in calls_of(c, "create_calendar_event"))),
]


def post(body):
    req = urllib.request.Request(URL, json.dumps(body).encode(), HEADERS)
    with urllib.request.urlopen(req, timeout=900) as r:
        return json.load(r)


def run_case(spec, case):
    """spec is a model alias, optionally with @effort (e.g. gpt@medium)."""
    model, _, effort = spec.partition("@")
    extra = {"chat_template_kwargs": {"enable_thinking": True, "reasoning_effort": effort}} if effort else {}
    cid, cat, prompt, check = case
    msgs = [{"role": "user", "content": prompt}]
    calls, invalid, missing_req, tokens, turns, err = [], 0, 0, 0, 0, None
    final = ""
    t0 = time.time()
    try:
        for turns in range(1, MAX_TURNS + 1):
            r = post({"model": model, "messages": msgs, "tools": TOOLS,
                      "max_tokens": MAX_TOKENS, "temperature": 0, **extra})
            tokens += (r.get("usage") or {}).get("completion_tokens") or 0
            m = r["choices"][0]["message"]
            tcs = m.get("tool_calls") or []
            if not tcs:
                final = m.get("content") or ""
                break
            msgs.append({"role": "assistant", "content": m.get("content") or "", "tool_calls": tcs})
            for tc in tcs:
                name = tc["function"]["name"]
                try:
                    args = json.loads(tc["function"].get("arguments") or "{}")
                    if not isinstance(args, dict):
                        raise ValueError("args not an object")
                except Exception:  # noqa: BLE001
                    invalid += 1
                    args = {}
                    res = {"error": "arguments are not valid JSON"}
                else:
                    if any(k not in args for k in REQUIRED.get(name, [])):
                        missing_req += 1
                    res = run_tool(name, args)
                calls.append((name, args))
                msgs.append({"role": "tool", "tool_call_id": tc.get("id", ""), "content": json.dumps(res, ensure_ascii=False)})
        else:
            err = "max_turns"
    except urllib.error.HTTPError as e:
        err = f"HTTP {e.code}: {e.read()[:300].decode(errors='replace')}"
    except Exception as e:  # noqa: BLE001
        err = repr(e)[:300]
    try:
        ok = bool(check(calls, final)) and err is None
    except Exception as e:  # noqa: BLE001
        ok, err = False, (err or "") + f" checker: {e!r}"
    return {"model": spec, "id": cid, "category": cat, "pass": ok, "turns": turns,
            "seconds": round(time.time() - t0, 1), "completion_tokens": tokens,
            "invalid_json": invalid, "missing_required": missing_req, "error": err,
            "calls": calls, "final": final[:1500]}


def main():
    out, models = sys.argv[1], sys.argv[2:]
    with open(out, "a", encoding="utf-8") as fh:
        for model in models:
            for case in CASES:
                res = run_case(model, case)
                fh.write(json.dumps(res, ensure_ascii=False) + "\n")
                fh.flush()
                print(f"{model:8} {res['id']:3} {'PASS' if res['pass'] else 'FAIL'} "
                      f"t={res['turns']} {res['seconds']}s tok={res['completion_tokens']} "
                      f"calls={[n for n, _ in res['calls']]} err={res['error']}", flush=True)


if __name__ == "__main__":
    main()
