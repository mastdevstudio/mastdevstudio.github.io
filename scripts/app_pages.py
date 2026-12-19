"""Generate static application pages from the cards in index.html."""
from html import escape, unescape
from pathlib import Path
import json
import re
from textwrap import indent, dedent

root = Path(__file__).resolve().parents[1]
details = json.loads((root / "scripts/app_details.json").read_text(encoding="utf-8"))
home = (root / "index.html").read_text(encoding="utf-8")
header, content = home.split('<main id="obsah" class="shell">')
cards, footer = content.split("</main>")
site = "https://mastdevstudio.github.io/"

def mobile_gallery(slug):
    if slug != "spoolguard":
        return ""
    buttons = []
    for key, label in [
        ("filamenty", "Aktivní cívky a zbývající gramy"),
        ("tisk", "Zadání spotřeby a příjemce tisku"),
        ("sklad", "Dashboard s hodnotou zásob"),
    ]:
        src = f"assets/{slug}-{key}.png"
        buttons.append(f'''          <button class="app-screen-trigger" type="button" data-gallery="{slug}" data-fullsrc="{src}" data-alt="{label}" aria-label="Zvětšit: {label}">
            <img class="app-screen" src="{src}" alt="{label}" width="1179" height="2556" loading="lazy" decoding="async">
          </button>''')
    images = "\n".join(buttons)
    return f'''
      <section class="mobile-gallery">
        <h2>SpoolGuard na iPhonu</h2>
        <div class="app-screens">
{images}
        </div>
      </section>'''


for slug, card in re.findall(r'<article class="app" id="([a-z0-9-]+)">(.*?)</article>', cards, re.S):
    path = f"apps/{slug}/"
    name = re.search(r'<h4><a class="app-link" href="' + path + r'">(.*?)<span', card)[1]
    description = re.search(r"<p>(.*?)</p>", card, re.S)[1]
    description = escape(unescape(" ".join(description.split())))
    head = re.sub(r"<title>.*?</title>", f"<title>{name} | Mast Dev Studio</title>", header)
    for key, value in [("description", description), ("og:description", description),
                       ("og:title", f"{name} | Mast Dev Studio")]:
        head = re.sub(f'("{key}" content=")[^"]*', lambda m: m[1] + value, head)
    head = head.replace(site, site + path).replace('href="./"', 'href="../../"')
    head = head.replace('href="#aplikace"', 'href="../../#aplikace"').replace('href="#modely"', 'href="../../#modely"')
    card = re.sub(r"<h4>.*?</h4>", f"<h1>{name}</h1>", card)
    card = indent(dedent(card.expandtabs().rstrip()).strip(), "      ")
    info, previews = card.split('<p class="screens-label">')
    previews, actions = previews.split('<div class="actions">')
    width, height = re.search(r'width="(\d+)" height="(\d+)"', previews).groups()
    layout = " landscape" if int(width) > int(height) else ""
    gallery = indent('<p class="screens-label">' + previews.strip(), "  ")
    guide = "\n".join(
        f'        <section>\n          <h2>{escape(title)}</h2>\n'
        f'          <p>{escape(text)}</p>\n        </section>'
        for title, text in details[slug]
    )
    page = f'''{head}<main id="obsah" class="shell">
    <a class="back-link" href="../../#{slug}">← Zpět na přehled aplikací a her</a>
    <article class="app app-detail">
{info.rstrip()}
      <div class="app-previews{layout}">
      {gallery}
      </div>
      <div class="actions">{actions}{mobile_gallery(slug)}
      <div class="app-guide">
{guide}
      </div>
    </article>
  </main>{footer}'''
    page = re.sub(r'((?:href|src)=")(?=assets/|privacy/|manuals/|js/|styles\.css)', r'\1../../', page)
    target = root / path
    target.mkdir(parents=True, exist_ok=True)
    (target / "index.html").write_text(page, encoding="utf-8")
