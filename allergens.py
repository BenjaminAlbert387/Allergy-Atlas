"""Keyword allergen detector for recipe ingredient lines (UK/EU 14 allergens).
Each rule is (pattern, strip): `strip` removes false-friend phrases (e.g. "coconut milk")
before matching. FREE_FROM: a line saying "gluten-free", "vegan" etc. skips that allergen."""
import re
from functools import lru_cache

RULES = {
 "Celery": (r"\b(celery|celeriac)\b", ""),
 "Crustaceans": (r"\b(shrimps?|prawns?|crabs?|lobsters?|langoustines?|crayfish|crawfish|krill|scampi|belacan|terasi)\b", r"crab\s*apples?"),
 "Eggs": (r"\b(eggs?|egg yolks?|egg whites?|mayonnaise|mayo|meringue|aioli|hollandaise|custard)\b", ""),
 "Fish": (r"\b(fish|catfish|anchov(y|ies)|salmon|tuna|cod|haddock|trout|sardines?|mackerel|herring|sea bass|halibut|tilapia|bonito|katsuobushi|dashi|worcester(shire)?|surimi|roe|caviar|bagoong|nuoc mam|nam pla)\b", ""),
 "Gluten": (r"\b(wheat|flour|bread(crumbs?)?|panko|pasta|spaghetti|macaroni|lasagn[ae]|noodles?|ramen|udon|couscous|bulgur|semolina|farro|spelt|rye|barley|malt|oats?|seitan|pitt?a|naan|tortillas?|ladyfingers?|biscuits?|crackers?|beer|ale|lager|stout|soy sauce|gnocchi|pastry|filo|phyllo|wontons?|dumpling wrappers?)\b",
   r"(rice|corn|chickpea|gram|almond|coconut|potato|tapioca|cassava|buckwheat|masa)\s+flour|(rice|glass|cellophane|mung bean|shirataki|sweet potato|konjac)\s+(vermicelli|noodles?)|corn\s+tortillas?|tortilla\s+chips|(ginger|root)\s+(ale|beer)|(prawn|shrimp|rice)\s+crackers?|pasta\s+sauce"),
 "Lupin": (r"\b(lupin|lupine|lupini)\b", ""),
 "Milk": (r"\b(milk|cream|butter|buttermilk|cheese|cheddar|mozzarella|parmesan|parmigiano|pecorino|ricotta|mascarpone|feta|halloumi|brie|paneer|yogh?urt|ghee|custard|whey|casein|lactose|kefir|cr[eè]me fra[iî]che|quark|skyr|labneh)\b",
   r"(coconut|almond|oat|soy|soya|rice|cashew|hazelnut|nut|peanut|shea|cocoa|cacao|plant|apple|pumpkin|sunflower|seed|cookie)\s+(milk|cream|butter|yogh?urt|cheese)|cream of tartar|butter\s+(beans?|lettuce|leaf)"),
 "Molluscs": (r"\b(mussels?|clams?|squid|calamari|oysters?|scallops?|octopus|snails?|escargot|abalone|cockles?|whelks?|cuttlefish|conch|winkles?)\b", ""),
 "Mustard": (r"\b(mustard|dijon)\b", ""),
 "Peanuts": (r"\b(peanuts?|groundnuts?|arachis)\b", ""),
 "Sesame": (r"\b(sesame|tahini|tahina|halva|halvah|hummus|houmous|za'?atar)\b", ""),
 "Soya": (r"\b(soy|soya|soybeans?|tofu|tempeh|miso|edamame|tamari|hoisin|natto|shoyu|teriyaki|kecap manis|gochujang|doenjang)\b", ""),
 "Sulphites": (r"\b(wine|cider|sherry|marsala|vermouth|balsamic|dried apricots?|raisins?|sultanas?|dried fruit|prunes?|brandy|cognac|beer)\b", ""),
 "Tree nuts": (r"\b(almonds?|hazelnuts?|walnuts?|cashews?|pecans?|pistachios?|brazil nuts?|macadamias?|pine nuts?|pine kernels?|praline|marzipan|amaretto|nutella|mixed nuts|tree nuts?|nuts?)\b", ""),
}
FREE_FROM = {
 "Gluten": r"gluten[- ]?free",
 "Milk": r"(dairy|lactose)[- ]?free|vegan|non[- ]?dairy|plant[- ]based",
 "Eggs": r"egg[- ]?free|vegan",
 "Tree nuts": r"nut[- ]?free",
 "Peanuts": r"nut[- ]?free",
}
ALLERGENS = list(RULES)
_R = {n: (re.compile(p, re.I), re.compile(s, re.I) if s else None) for n, (p, s) in RULES.items()}
_F = {n: re.compile(p, re.I) for n, p in FREE_FROM.items()}


_ANY = re.compile("|".join("(?:%s)" % p for p, _ in RULES.values()), re.I)  # quick reject for lines with no keyword at all


@lru_cache(maxsize=500_000)
def _names(line):
    if not _ANY.search(line):
        return ()
    out = []
    for name, (pat, strip) in _R.items():
        if name in _F and _F[name].search(line):
            continue
        if pat.search(strip.sub(" ", line) if strip else line):
            out.append(name)
    return tuple(out)


def detect(line):
    """Return {allergen: ingredient line} for every allergen keyword found in one line."""
    return {n: line.strip() for n in _names(line)}


def detect_recipe(lines):
    """Return {allergen: first ingredient line that triggered it} for a whole recipe."""
    out = {}
    for line in lines:
        for name in _names(line):
            out.setdefault(name, line.strip())
    return out
