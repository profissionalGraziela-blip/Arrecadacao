import json, re, os, datetime
from playwright.sync_api import sync_playwright

CAMPS = [
    {"id": "maria",  "nome": "Sonho da Maria",   "url": "https://makeawishbr.donorsupport.co/page/FUNMGZYRJVT"},
    {"id": "pedro",  "nome": "O sonho do Pedro", "url": "https://makeawishbr.donorsupport.co/page/FUNKYTWYWAN"},
    {"id": "emilly", "nome": "Emilly V. C. S.",  "url": "https://makeawishbr.donorsupport.co/page/hap_emilly-v-c-s_o"},
]
RX = re.compile(r"R\$\s*([\d\.]+,\d{2})\s*arrecadados\s*da\s*meta\s*de\s*R\$\s*([\d\.]+,\d{2})", re.I)

def num(s):
    return float(s.replace(".", "").replace(",", "."))

antigo = {}
if os.path.exists("data.json"):
    with open("data.json", encoding="utf-8") as f:
        antigo = {c["id"]: c for c in json.load(f).get("campanhas", [])}

resultado = []
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    for c in CAMPS:
        item = {"id": c["id"], "nome": c["nome"], "url": c["url"]}
        try:
            page.goto(c["url"], wait_until="networkidle", timeout=60000)
            page.wait_for_function("document.body.innerText.includes('arrecadados')", timeout=30000)
            m = RX.search(page.inner_text("body"))
            item["arrecadado"], item["meta"] = num(m.group(1)), num(m.group(2))
            item["atualizado"] = datetime.datetime.utcnow().isoformat() + "Z"
        except Exception as e:
            print("Falhou", c["id"], e)
            item.update({k: antigo.get(c["id"], {}).get(k) for k in ("arrecadado", "meta", "atualizado")})
        resultado.append(item)
    browser.close()

with open("data.json", "w", encoding="utf-8") as f:
    json.dump({"campanhas": resultado}, f, ensure_ascii=False, indent=2)
print(json.dumps(resultado, ensure_ascii=False, indent=2))
