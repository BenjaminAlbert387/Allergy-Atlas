#!/usr/bin/env python3
"""Allergen Atlas pipeline (Python 3.9+, standard library only).

  python pipeline.py crawl sites.txt recipes.jsonl [--per-site 200]
  python pipeline.py from-csv recipes.csv recipes.jsonl [--title title --ingredients ingredients --url link --tags tags --url-template URL]
  python pipeline.py build recipes.jsonl data.json [--min 3] [--cap 30] [--min-country 100] [--note TEXT]

Then open the Allergen Atlas page and click "Load data.json".
crawl: polite (robots.txt, crawl-delay, >=2s between requests), reads each site's sitemap, only
fetches URLs whose slug looks like a dish in DISHES, extracts schema.org Recipe JSON-LD.
Check each site's terms of service before crawling; robots.txt alone is not permission."""
import argparse, csv, gzip, random, unicodedata, json, re, sys, time, urllib.error, urllib.request, urllib.robotparser
from collections import Counter, defaultdict
from datetime import datetime, timezone
from html import unescape
from urllib.parse import urlparse

from allergens import ALLERGENS, detect_recipe, line_names

AIDX = {a: i for i, a in enumerate(ALLERGENS)}

UA = "AllergenAtlasBot/0.1 (research prototype; contact: CHANGE-ME@example.com)"  # edit before crawling

# name; country; regex matched against the lower-cased recipe title (or URL slug). Add your own dishes.
DISHES = r"""
Pad Thai; Thailand; pad\s+thai|phad\s+thai
Thai green curry; Thailand; green curry
Tom yum; Thailand; tom\s+yum
Massaman curry; Thailand; massaman
Satay; Indonesia; satay
Gado-gado; Indonesia; gado[- ]gado
Nasi goreng; Indonesia; nasi goreng
Margherita pizza; Italy; margherita
Pesto pasta; Italy; pesto (pasta|spaghetti|linguine)|(pasta|spaghetti|linguine) (with|al) pesto
Carbonara; Italy; carbonara
Lasagne; Italy; lasagn[ae]
Tiramisu; Italy; tiramisu
Risotto; Italy; risotto
Tikka masala; India; tikka masala
Korma; India; korma
Chana masala; India; chana masala|chole\b
Palak paneer; India; palak paneer|saag paneer
Butter chicken; India; butter chicken|murgh makhani
Ramen; Japan; ramen
Tempura; Japan; tempura
Teriyaki; Japan; teriyaki
Miso soup; Japan; miso soup
Kung pao chicken; China; kung\s+pao|gong\s*bao
Mapo tofu; China; ma?po tofu
Jiaozi (dumplings); China; jiaozi|potstickers?
Mole poblano; Mexico; mole poblano
Tacos al pastor; Mexico; al pastor
Guacamole; Mexico; guacamole
Enchiladas; Mexico; enchiladas?
Paella; Spain; paella
Gazpacho; Spain; gazpacho
Falafel; Lebanon; falafel
Hummus; Lebanon; hummus|houmous
Beef bourguignon; France; bourguignon
Ratatouille; France; ratatouille
Crepes; France; cr[eê]pes?
Moussaka; Greece; moussaka
Pho; Vietnam; \bph[oở]\b
Bibimbap; South Korea; bibimbap
Jollof rice; Nigeria; jollof
Goulash; Hungary; goulash
Shepherd's pie; United Kingdom; shepherd'?s pie|cottage pie
Pannukakku and kropsu; Finland; pannu ?kakku|kropsu|kropser|finnish (oven |baked )?pancake
Pulla and nisu; Finland; \bpulla\b|\bnisu\b
Finnish rye bread; Finland; limppa|ruisleipa|rieska|finnish (rye )?bread
Finnish meatballs; Finland; finnish meatballs|lihapullat
Finnish pea soup; Finland; hernekeitto|finnish.*pea soup
Lohikeitto (salmon soup); Finland; lohikeitto|finnish.*salmon
Karelian pies; Finland; karelian|karjalan
Laatikko (Finnish casseroles); Finland; laatikko
Glogi; Finland; \bglogi\b
Finnish berry desserts; Finland; mustikka|kiisseli|vispipuuro|finnish.*(blueberry|lingonberry|cranberry)
Rosolli; Finland; rosolli
Other Finnish dishes; Finland; finn(ish|land)
Eggplant parmesan; Italy; eggplant parm|aubergine parm
Chicken or veal parmigiana; Italy; chicken parm|parmigiana
Spaghetti and meatballs; Italy; spaghetti\W*(and|amp|n|with)?\W*meatballs
Fettuccine Alfredo; Italy; alfredo
Bolognese; Italy; bolognese
Gnocchi; Italy; gnocchi
Minestrone; Italy; minestrone
Bruschetta; Italy; bruschetta
Caprese; Italy; caprese
Osso buco; Italy; osso bucc?o
Panna cotta; Italy; panna cotta
Biscotti; Italy; biscotti
Focaccia; Italy; focaccia
Calzone; Italy; calzone
Manicotti and stuffed shells; Italy; manicotti|stuffed shells
Ravioli; Italy; ravioli
Tortellini; Italy; tortellini
Pasta e fagioli; Italy; pasta e fagioli|pasta fagioli
Polenta; Italy; polenta
Cannoli; Italy; cannoli
Arancini; Italy; arancini
Frittata; Italy; frittata
Pizza; Italy; \bpizzas?\b
Spaghetti; Italy; \bspaghetti\b(?! squash)
Quiche; France; quiche
French onion soup; France; french onion soup
Coq au vin; France; coq au vin
Creme brulee; France; creme brulee
Souffle; France; souffle
Madeleines; France; madeleines?
Tarte Tatin; France; tarte tatin
Chocolate mousse; France; chocolate mousse
Nicoise salad; France; nicoise
Potatoes dauphinoise; France; dauphinoise?
Cassoulet; France; cassoulet
Bouillabaisse; France; bouillabaisse
Eclairs and profiteroles; France; eclairs?|profiteroles?
Spanish tortilla; Spain; spanish tortilla|tortilla espanola
Churros; Spain; churros?
Patatas bravas; Spain; patatas bravas
Flan; Spain; ^(?!.*(onion|leek|spinach|bacon|asparagus|mushroom|ham|tomato|rhubarb|fruit|apple|pear|plum|cherry)).*\bflan\b
Greek salad; Greece; greek salad
Spanakopita; Greece; spanakopita
Tzatziki; Greece; tzatziki
Souvlaki and gyros; Greece; souvlaki|\bgyros?\b
Pastitsio; Greece; pastitsio
Dolmades; Greece; dolmad|dolmas
Avgolemono; Greece; avgolemono
Baklava; Turkey; baklava
Tabbouleh; Lebanon; tabb?ouleh|tabouli
Baba ganoush; Lebanon; baba gh?anou
Shawarma; Lebanon; shawarma|shwarma
Fattoush; Lebanon; fattoush
Shakshuka; Tunisia; shakshuka|shakshouka
Tagine; Morocco; tagine|tajine
Couscous; Morocco; couscous
Biryani; India; biryani|biriyani
Samosas; India; samosas?
Naan; India; \bnaan\b
Dal; India; \bdal\b|\bdhal\b|\bdaal\b
Aloo gobi; India; aloo gobi
Tandoori chicken; India; tandoori
Rogan josh; India; rogan josh
Vindaloo; India; vindaloo
Raita; India; raita
Chutney; India; chutney
Chai; India; \bchai\b
Thai red curry; Thailand; red curry
Tom kha; Thailand; tom kha
Fried rice; China; fried rice
Chow mein and lo mein; China; chow mein|lo mein
Sweet and sour; China; sweet\W*(and|amp|n)?\W*sour
Hot and sour soup; China; hot\W*(and|amp|n)?\W*sour
General Tso chicken; China; general ts?o
Beef and broccoli; China; beef\W*(and|amp|with)?\W*broccoli
Egg rolls; China; egg rolls?
Spring rolls; China; spring rolls?
Wonton soup; China; wonton
Egg drop soup; China; egg drop
Congee; China; congee
Char siu; China; char siu
Sushi; Japan; sushi
Tonkatsu and katsu; Japan; tonkatsu|\bkatsu\b
Udon; Japan; udon
Soba; Japan; \bsoba\b
Yakitori; Japan; yakitori
Gyoza; Japan; gyoza
Okonomiyaki; Japan; okonomiyaki
Kimchi; South Korea; kimchi
Bulgogi; South Korea; bulgogi
Japchae; South Korea; japchae
Kimbap; South Korea; kimbap|gimbap
Banh mi; Vietnam; banh mi
Rendang; Indonesia; rendang
Laksa; Malaysia; laksa
Chicken adobo; Philippines; ^(?!.*(mexican|puerto|chipotle)).*\b(chicken|pork)\W+adobo\b|^(?!.*(mexican|puerto|chipotle)).*\badobo\W+(chicken|pork)\b|filipino\W+adobo
Lumpia; Philippines; lumpia
Pico de gallo; Mexico; pico de gallo
Salsa; Mexico; \bsalsa\b
Quesadillas; Mexico; quesadillas?
Burritos; Mexico; burritos?
Fajitas; Mexico; fajitas?
Nachos; Mexico; nachos?
Tamales; Mexico; tamales?
Refried beans; Mexico; refried beans
Mexican rice; Mexico; mexican rice|spanish rice
Tortilla soup; Mexico; tortilla soup
Chiles rellenos; Mexico; chiles? rellenos
Huevos rancheros; Mexico; huevos rancheros
Carnitas; Mexico; carnitas
Pozole; Mexico; pozole|posole
Taco salad; Mexico; taco salad
Tacos; Mexico; \btacos?\b
Ceviche; Peru; ceviche
Lomo saltado; Peru; lomo saltado
Feijoada; Brazil; feijoada
Chimichurri; Argentina; chimichurri
Cuban sandwich; Cuba; cuban sandwich|cubano
Ropa vieja; Cuba; ropa vieja
Jerk chicken; Jamaica; \bjerk\b
Sauerkraut; Germany; sauerkraut
Bratwurst; Germany; bratwurst|\bbrats\b
Spaetzle; Germany; spatzle|spaetzle
Sauerbraten; Germany; sauerbraten
Black Forest cake; Germany; black forest
Pretzels; Germany; pretzels?
Schnitzel; Austria; schnitzel
Strudel; Austria; strudel
Chicken paprikash; Hungary; paprikash
Pierogi; Poland; pierogi|pirogi
Bigos; Poland; bigos
Borscht; Russia; borsch?t
Beef stroganoff; Russia; stroganoff
Blini; Russia; blini
Swedish meatballs; Sweden; swedish meatballs
Fondue; Switzerland; fondue
Fish and chips; United Kingdom; fish\W*(and|amp|n)?\W*chips
Yorkshire pudding; United Kingdom; yorkshire pudding
Bangers and mash; United Kingdom; bangers
Trifle; United Kingdom; trifle
Sticky toffee pudding; United Kingdom; sticky toffee
Beef Wellington; United Kingdom; wellington
Cornish pasties; United Kingdom; pasties|\bpasty\b
Scotch eggs; United Kingdom; scotch eggs?
Scones; United Kingdom; scones?
Shortbread; United Kingdom; shortbread
Irish stew; Ireland; irish stew
Irish soda bread; Ireland; soda bread
Colcannon; Ireland; colcannon
Pavlova; Australia; pavlova
Anzac biscuits; Australia; anzac
Poutine; Canada; poutine
Nanaimo bars; Canada; nanaimo
Butter tarts; Canada; butter tarts?
Bobotie; South Africa; bobotie
Mac and cheese; United States; mac(aroni)?\W*(and|amp|n)?\W*cheese
Meatloaf; United States; meat ?loaf
Chili; United States; chili con carne|\bchili\W*(ii+|\d+)?\W*$|\bchili\W+(with|made|for)\b
Pot roast; United States; pot roast
Fried chicken; United States; fried chicken|chicken fried
Chicken wings; United States; chicken wings?|buffalo wings?|\bwings\b
Burgers; United States; \bburgers?\b|hamburgers?
Sloppy joes; United States; sloppy joes?
Grilled cheese; United States; grilled cheese
Coleslaw; United States; cole ?slaw|\bslaw\b
Potato salad; United States; potato salad
Baked beans; United States; baked beans
Cornbread; United States; corn ?bread
Biscuits and gravy; United States; biscuits?\W*(and|amp|n)?\W*gravy
Clam chowder; United States; clam chowder
Banana bread; United States; banana bread
Chocolate chip cookies; United States; chocolate chip cookies?
Brownies; United States; \bbrownies?\b
Apple pie; United States; apple pie
Pumpkin pie; United States; pumpkin pie
Pecan pie; United States; pecan pie
Fruit cobbler; United States; cobbler
Chicken pot pie; United States; pot pie
Jambalaya; United States; jambalaya
Gumbo; United States; gumbo
Barbecue ribs; United States; (bbq|barbecue|barbecued|baby back|spare|country[- ]style|st\.? louis)\W+ribs
Stuffing; United States; \bstuffing\b
Pancakes; No single origin; pancakes?
Waffles; No single origin; waffles?
Cheesecake; No single origin; cheesecakes?
French toast; No single origin; french toast
Chicken noodle soup; No single origin; chicken noodle
Chicken salad; No single origin; chicken salad
Fruit salad; No single origin; fruit salad
Meatballs; No single origin; meatballs?
Stir-fry; No single origin; stir[- ]?fry
Curry; No single origin; \bcurry\b|curried
"""
DISH_RX = [(n, c, re.compile(rx)) for n, c, rx in (tuple(x.strip() for x in l.split(";")) for l in DISHES.strip().splitlines())]

CUISINES = {k: v.replace("_", " ") for k, v in (x.split("=") for x in """american=United_States italian=Italy mexican=Mexico
indian=India chinese=China japanese=Japan thai=Thailand french=France greek=Greece spanish=Spain german=Germany korean=South_Korea
vietnamese=Vietnam lebanese=Lebanon moroccan=Morocco turkish=Turkey irish=Ireland english=United_Kingdom scottish=United_Kingdom
welsh=United_Kingdom british=United_Kingdom indonesian=Indonesia filipino=Philippines brazilian=Brazil portuguese=Portugal
russian=Russia polish=Poland hungarian=Hungary swedish=Sweden swiss=Switzerland danish=Denmark dutch=Netherlands egyptian=Egypt
pakistani=Pakistan peruvian=Peru cuban=Cuba south-african=South_Africa australian=Australia canadian=Canada malaysian=Malaysia
belgian=Belgium austrian=Austria norwegian=Norway finnish=Finland ethiopian=Ethiopia nigerian=Nigeria colombian=Colombia
jamaican=Jamaica""".split())}  # dataset cuisine tag -> country (regional tags like "asian" are skipped)


SAUCE_DISHES = {"Bolognese", "Tzatziki", "Chimichurri", "Salsa", "Pico de gallo", "Chutney", "Raita", "Fettuccine Alfredo"}
COMPONENT = re.compile(r"\b(sauce|dressing|marinade|rub|seasoning|dough|crust|glaze|topping|syrup|mix|crusted|glazed|coated|powder|paste)\b")
CONNECTOR = re.compile(r"\b(with|over|topped|atop|served|stuffed)\b|\bw/")


def match_dish(text):
    """First dish whose pattern matches the title. Skips titles where the dish is only a side or
    component ("Salmon with Pineapple Salsa", "Teriyaki Sauce", "Pizza Dough")."""
    text = "".join(c for c in unicodedata.normalize("NFKD", text.lower()) if not unicodedata.combining(c))
    for name, country, rx in DISH_RX:
        m = rx.search(text)
        if not m or CONNECTOR.search(text[:m.start()]):
            continue
        if name not in SAUCE_DISHES and COMPONENT.search(text):
            continue
        return name, country
    return None


# ---------- fetching ----------
def fetch(url, limit=3_000_000):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=20) as r:
        data = r.read(limit)
    if url.endswith(".gz"):
        data = gzip.decompress(data)
    return data.decode("utf-8", "replace")


class Site:
    def __init__(self, domain):
        self.base, self.last, self.ok = "https://" + domain, 0.0, True
        self.rp = urllib.robotparser.RobotFileParser()
        try:
            self.rp.parse(fetch(self.base + "/robots.txt").splitlines())
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                self.rp.parse([])  # no robots.txt = no restrictions
            else:
                self.ok = False
        except Exception:
            self.ok = False
        self.delay = max(2.0, float(self.rp.crawl_delay(UA) or 0)) if self.ok else 2.0

    def get(self, url):
        if not self.rp.can_fetch(UA, url):
            return None
        time.sleep(max(0, self.delay - (time.time() - self.last)))
        self.last = time.time()
        return fetch(url)


def sitemap_urls(site, max_maps=40):
    todo, seen, out = list(site.rp.site_maps() or [site.base + "/sitemap.xml"]), set(), []
    while todo and len(seen) < max_maps:
        sm = todo.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        try:
            xml = site.get(sm)
        except Exception:
            continue
        if not xml:
            continue
        locs = [unescape(x) for x in re.findall(r"<loc>\s*(.*?)\s*</loc>", xml, re.S)]
        (todo if "<sitemapindex" in xml else out).extend(locs)
    return out


def slug(url):
    return re.sub(r"[-_/]+", " ", urlparse(url).path.lower())


# ---------- parsing ----------
def find_recipe(node):
    if isinstance(node, list):
        for n in node:
            r = find_recipe(n)
            if r:
                return r
    elif isinstance(node, dict):
        t = node.get("@type")
        if "Recipe" in (t if isinstance(t, list) else [t]):
            return node
        return find_recipe(node.get("@graph", []))


def extract_recipe(page, url):
    for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', page, re.S | re.I):
        try:
            r = find_recipe(json.loads(m.group(1)))
        except ValueError:
            continue
        if r and isinstance(r.get("recipeIngredient"), list):
            ing = [re.sub(r"\s+", " ", unescape(str(x))).strip() for x in r["recipeIngredient"]]
            return {"url": url, "site": urlparse(url).netloc.removeprefix("www."),
                    "title": unescape(str(r.get("name", ""))), "ingredients": [i for i in ing if i]}


# ---------- commands ----------
def crawl(sites_file, out, per_site):
    try:
        done = {json.loads(l)["url"] for l in open(out, encoding="utf-8")}
    except FileNotFoundError:
        done = set()
    domains = [l.strip() for l in open(sites_file) if l.strip() and not l.startswith("#")]
    with open(out, "a", encoding="utf-8") as f:
        for d in domains:
            site = Site(d)
            if not site.ok:
                print("skipping (robots.txt unreachable):", d)
                continue
            urls = [u for u in sitemap_urls(site) if match_dish(slug(u)) and u not in done][:per_site]
            print(d, "->", len(urls), "candidate pages")
            for u in urls:
                try:
                    r = extract_recipe(site.get(u) or "", u)
                except Exception as e:
                    print("  failed", u, e)
                    continue
                if r:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
                    f.flush()


def from_csv(src, out, tcol, icol, ucol, tagcol, template):
    csv.field_size_limit(sys.maxsize)
    with open(src, newline="", encoding="utf-8") as f, open(out, "w", encoding="utf-8") as o:
        for row in csv.DictReader(f):
            try:
                ing = json.loads(row[icol])
            except (ValueError, TypeError):
                ing = (row[icol] or "").split(";")
            ing = [str(i).strip() for i in ing if str(i).strip()] if isinstance(ing, list) else []
            try:
                tags = json.loads(row.get(tagcol) or "[]") if tagcol else []
            except ValueError:
                tags = []
            title = row[tcol] or ""
            url = row.get(ucol) or ""
            if template:  # e.g. https://www.food.com/recipe/{slug}-{id}
                url = template.format(id=row.get("id", ""), slug=re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-"))
            if url and not url.startswith("http"):
                url = "https://" + url
            o.write(json.dumps({"url": url, "site": urlparse(url).netloc.removeprefix("www."), "title": title,
                                "ingredients": ing, "cuisines": sorted({CUISINES[t] for t in tags if t in CUISINES})},
                               ensure_ascii=False) + "\n")


# Dish types for recipes that match no specific dish. The last matching word of the main part of the title wins.
CATEGORIES = """
Cakes: cake cakes cupcake cupcakes torte fruitcake gingerbread shortcake
Cookies: cookie cookies macaroons snickerdoodles wafers
Bars and squares: bars squares blondies slice
Muffins: muffins muffin popovers
Breads and rolls: bread breads rolls roll buns loaf biscuits bagels flatbread
Doughs, crusts and pastry: dough crust crusts pastry
Pies and tarts: pie pies tart tarts crisp crumble galette cobbler
Puddings and custards: pudding puddings custard mousse parfait parfaits trifle kugel gelatin
Frozen desserts: sorbet sherbet popsicles pops gelato granita cream
Candy and confections: fudge candy candies truffles toffee brittle caramels bark pralines marshmallows clusters treats
Frostings and fillings: frosting icing filling
Other desserts: dessert desserts delight bites crunch puffs cups chocolate
Dumplings, fritters and doughnuts: dumplings dumpling fritters doughnuts donuts
Soups: soup soups chowder bisque broth
Stews: stew stews cacciatore ragout
Salads: salad salads slaw
Casseroles and bakes: casserole casseroles bake bakes gratin strata tetrazzini
Sandwiches and wraps: sandwich sandwiches wrap wraps panini melt subs
Pasta dishes: pasta noodles noodle penne linguine fettuccine ziti orzo rigatoni macaroni primavera
Rice and grain dishes: rice pilaf quinoa grits barley
Breakfast dishes: oatmeal granola breakfast toast
Egg dishes: eggs egg omelet omelette scramble
Potato and root vegetable dishes: potato potatoes fries hash
Vegetable dishes: vegetables veggies broccoli carrots carrot cauliflower zucchini squash asparagus spinach cabbage greens peppers pepper tomatoes tomato eggplant mushroom mushrooms onions onion peas beets sprouts corn artichokes cucumber celery kale
Bean, lentil and tofu dishes: beans bean lentils lentil chickpeas tofu
Chicken dishes: chicken breasts breast thighs cutlets nuggets marsala drumsticks
Turkey and other poultry: turkey duck hens quail
Beef dishes: beef
Pork, ham and sausage dishes: pork ham sausage bacon sausages dogs
Lamb and game: lamb venison rabbit
Roasts, steaks and chops: roast roasts steak steaks brisket tenderloin loin chops chop ribs spareribs
Fish dishes: fish salmon tuna tilapia cod halibut catfish fillets trout snapper
Shellfish dishes: shrimp prawns scallops crab mussels clams lobster scampi crawfish oysters
Kebabs and skewers: kabobs kebabs skewers
Appetizers and snacks: appetizer appetizers snack snacks crackers chips popcorn nuts pecans balls ball wedges crisps pinwheels
Dips and spreads: dip dips spread spreads pate butter
Cheese and yogurt dishes: cheese brie parmesan
Sauces, gravies and condiments: sauce sauces gravy pesto glaze topping
Marinades, rubs and seasonings: marinade marinades rub rubs seasoning
Salad dressings: dressing vinaigrette
Jams, pickles and relishes: jam jelly preserves pickles relish marmalade
Smoothies and shakes: smoothie smoothies shake shakes
Cocktails and punches: cocktail cocktails martini punch sangria margarita eggnog cooler
Tea, coffee and other drinks: tea coffee lemonade drink drinks cider latte
Fruit dishes: apples apple pears pear peaches strawberries bananas banana orange lemon pineapple fruit berries cherries
Cakes: shortcakes kuchen buckle
Cookies: gingersnaps crinkles meringues snowballs drops kisses haystacks chews
Pies and tarts: tartlets clafouti
Puddings and custards: fool whip fluff ambrosia jello
Frozen desserts: slush freeze float sundaes
Candy and confections: treat
Breads and rolls: breadsticks challah loaves crescents tortillas twists
Breakfast dishes: muesli porridge cereal oats
Dumplings, fritters and doughnuts: puppies latkes
Savory pastries and pockets: empanadas pockets stromboli chimichangas pigs
Sauces, gravies and condiments: syrup marinara aioli mayonnaise ketchup mustard tapenade queso paste compote puree oil salt
Mixes and spice blends: mix mixes powder blend
Cocktails and punches: mojito daiquiri colada fizz spritzer margaritas liqueur kahlua mary wine beer
Smoothies and shakes: milkshake lassi
Tea, coffee and other drinks: juice milk cocoa mocha cappuccino limeade fresca
Cheese and yogurt dishes: yogurt ricotta
Potato and root vegetable dishes: yams taters plantains turnips parsnips
Vegetable dishes: okra cucumbers leeks choy medley saute succotash pumpkin hearts garlic
Appetizers and snacks: olives almonds peanuts walnuts seeds croutons crostini fingers sticks
Fish dishes: bass mahi swordfish flounder
Pork, ham and sausage dishes: kielbasa chorizo
Roasts, steaks and chops: mignon rib
Chicken dishes: pollo
Sandwiches and wraps: cheeseburgers sliders dog
Pasta dishes: mac
Beef dishes: meatloaves picadillo
Rice and grain dishes: john
Soups: stock
Salads: caviar
Stews: chili
Fruit dishes: applesauce figs oranges cranberries
"""
WORD2CAT = {w: c.strip() for c, ws in (l.split(":") for l in CATEGORIES.strip().splitlines()) for w in ws.split()}
PHRASES = [(re.compile(r"\b(crab|fish|salmon|tuna|potato|rice|zucchini|corn|vegetable|veggie)\s+cakes?\b|croquettes?|patties|patty"), "Patties and croquettes"),
           (re.compile(r"\bice\s+cream\b"), "Frozen desserts")]
SPLIT_RX = re.compile(r"\b(?:with|in|on|over|for|from|using|topped|stuffed|served)\b|\bw/")


def category(title):
    t = "".join(c for c in unicodedata.normalize("NFKD", re.sub(r"\([^)]*\)", " ", title.lower())) if not unicodedata.combining(c))
    for rx, cat in PHRASES:
        if rx.search(t):
            return cat
    t = re.sub(r"\b(green|string|wax|snap)\s+beans?\b", "greens", t)  # green beans are vegetables, not legumes
    for part in (SPLIT_RX.split(t)[0], t):
        for w in reversed(re.findall(r"[a-z]+", part)):
            if w in WORD2CAT:
                return WORD2CAT[w]
    return "Other recipes"


NSO = "No single origin"
IMPLIED = {"Fish and chips": ["Fish"]}  # only where the dish name itself guarantees the ingredient
KEYS = ("title", "site", "url", "ingredients", "hits", "mask")


def add(g, mask, make, size, entry):
    """Count a recipe in group g, list it as a source, and keep a random reservoir of examples with ingredients."""
    g["n"] += 1
    g["combos"][mask] += 1
    g["src"].append(entry)
    if len(g["res"]) < size:
        g["res"].append(make())
    else:
        j = random.randrange(g["n"])
        if j < size:
            g["res"][j] = make()


def pick(res, cap):
    """Choose up to cap examples, spread across allergen patterns so 'has' and 'free' both show."""
    buckets = defaultdict(list)
    for r in res:
        buckets[r["mask"]].append(r)
    lists, out = list(buckets.values()), []
    while len(out) < cap and any(lists):
        for l in lists:
            if l and len(out) < cap:
                out.append(l.pop())
    return out


ID_RX = re.compile(r"^https://www\.food\.com/recipe/.*?-(\d+)$")


def build(src, out, min_n, cap, min_country, note, generic_cap=6, split_min=150):
    random.seed(1)
    new = lambda: {"n": 0, "combos": Counter(), "res": [], "src": []}
    dish_g, type_g, countries, seen, uses_tpl = defaultdict(new), defaultdict(new), defaultdict(Counter), set(), False
    for line in open(src, encoding="utf-8"):
        r = json.loads(line)
        key = r.get("url") or r["title"]
        if key in seen or len(r["ingredients"]) < 3:
            continue
        seen.add(key)
        title = r["title"] = unescape(r["title"])
        m = match_dish(title)
        hits = detect_recipe(r["ingredients"])
        for a in IMPLIED.get(m[0] if m else "", ()):  # the dish name guarantees it, even if the ingredient list omits it
            hits.setdefault(a, "(implied by the recipe title)")
        mask = sum(1 << i for i, a in enumerate(ALLERGENS) if a in hits)
        for c in r.get("cuisines", []):
            countries[c][mask] += 1
        mid = ID_RX.match(r.get("url") or "")
        ref = int(mid.group(1)) if mid else (r.get("url") or "")
        uses_tpl = uses_tpl or bool(mid)
        make = lambda: {"title": title, "u": ref, "ingredients": r["ingredients"], "hits": hits, "mask": mask,
                        "lm": [sum(1 << AIDX[n] for n in line_names(l)) for l in r["ingredients"]]}
        entry = [title, ref, mask]
        if m:
            add(dish_g[m], mask, make, cap * 4, entry)
        else:
            cat, cu = category(title), r.get("cuisines", [])
            k = ("Other", NSO) if cat == "Other recipes" else (cat, cu[0] if len(cu) == 1 else NSO)
            add(type_g[k], mask, make, generic_cap * 4, entry)
    # small (type, country) groups fold into one "Mixed dishes (country)" group so every cuisine stays selectable
    for (cat, c), g in list(type_g.items()):
        if c != NSO and g["n"] < split_min:
            t = type_g[("Mixed dishes", c)]
            t["n"] += g["n"]; t["combos"].update(g["combos"]); t["src"].extend(g["src"])
            t["res"] = random.sample(t["res"] + g["res"], min(len(t["res"]) + len(g["res"]), generic_cap * 4))
            del type_g[(cat, c)]
    groups = [(n, c, g, cap) for (n, c), g in dish_g.items()]
    groups += [(cat if c == NSO else f"{cat} ({c})", c, g, generic_cap) for (cat, c), g in type_g.items()]
    dishes = [{"name": n, "country": c, "total": g["n"], "combos": sorted(g["combos"].items()), "recipes": pick(g["res"], k), "src": g["src"]}
              for n, c, g, k in sorted(groups, key=lambda x: x[0]) if g["n"] >= min_n]
    cs = [{"name": c, "combos": sorted(m.items())} for c, m in sorted(countries.items()) if sum(m.values()) >= min_country]
    doc = {"generated": datetime.now(timezone.utc).isoformat(), "note": note, "allergens": ALLERGENS, "dishes": dishes, "countries": cs}
    if uses_tpl:
        doc["urlTemplate"] = "https://www.food.com/recipe/{slug}-{id}"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, separators=(",", ":"))
    spec = sum(g["n"] for g in dish_g.values()); other = sum(g["n"] for (cat, _), g in type_g.items() if cat == "Other")
    listed = sum(len(d["src"]) for d in dishes)
    print(f"{len(seen)} recipes read: {spec} in specific dishes, {sum(g['n'] for g in type_g.values()) - other} in dish types, {other} in Other; "
          f"{listed} listed with a source link; {len(dishes)} groups, {len(cs)} cuisines -> {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("crawl"); c.add_argument("sites"); c.add_argument("out"); c.add_argument("--per-site", type=int, default=200)
    v = sub.add_parser("from-csv"); v.add_argument("src"); v.add_argument("out")
    v.add_argument("--title", default="title"); v.add_argument("--ingredients", default="ingredients"); v.add_argument("--url", default="link"); v.add_argument("--tags", default="tags"); v.add_argument("--url-template", default="")
    b = sub.add_parser("build"); b.add_argument("src"); b.add_argument("out"); b.add_argument("--min", type=int, default=1); b.add_argument("--cap", type=int, default=12); b.add_argument("--min-country", type=int, default=100); b.add_argument("--note", default=""); b.add_argument("--generic-cap", type=int, default=6); b.add_argument("--split-min", type=int, default=150)
    a = ap.parse_args()
    if a.cmd == "crawl": crawl(a.sites, a.out, a.per_site)
    elif a.cmd == "from-csv": from_csv(a.src, a.out, a.title, a.ingredients, a.url, a.tags, a.url_template)
    else: build(a.src, a.out, a.min, a.cap, a.min_country, a.note, a.generic_cap, a.split_min)
