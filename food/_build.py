# -*- coding: utf-8 -*-
"""Heartline Kitchen site builder — generates recipe pages, home and blog from _recipes.json + BLOG."""
import json, os, re, html

ROOT = os.path.dirname(os.path.abspath(__file__))
RECIPES = json.load(open(os.path.join(ROOT, "_recipes.json"), encoding="utf-8"))

NAV = [("slow-cooker.html", "Slow Cooker"), ("casseroles.html", "Casseroles"),
       ("soups.html", "Soups"), ("cooking-for-two.html", "For Two"), ("blog.html", "Blog")]

PAGES = {
 "soups": dict(
   title="Soup Recipes for Two — Heartline Kitchen",
   desc="Six from-scratch soups sized for two people: chicken noodle, beef barley, potato leek, split pea, vegetable and broccoli cheese. Plain ingredients, clear steps.",
   hero="img/soups.webp", eyebrow="Soups & stews", h1="Soups for two, from a real pot",
   intro="A small pot of soup beats two cans from the store, and it takes about the same time. These six are written for two people, so nothing sits in the fridge for a week.",
   imgs=["r-chicken-noodle", "r-beef-barley", "r-potato-leek", "r-split-pea", "r-vegetable-soup", "r-broccoli-cheese"]),
 "casseroles": dict(
   title="Casserole Recipes for Two — Heartline Kitchen",
   desc="Small-batch casseroles for two: tuna noodle, green bean, chicken and rice, scalloped potatoes with ham, cheesy beef and macaroni, and meatloaf for two.",
   hero="img/casseroles.webp", eyebrow="Casseroles", h1="Casseroles that fit an 8×8 dish",
   intro="Most casserole recipes feed a church supper. These are scaled down for an 8×8 pan, so you get dinner for two and maybe one lunch the next day.",
   imgs=["r-tuna-noodle", "r-green-bean", "r-chicken-rice", "r-scalloped", "r-mac-cheese", "r-meatloaf"]),
 "slow-cooker": dict(
   title="Slow Cooker Recipes for Two — Heartline Kitchen",
   desc="Crock-pot recipes for two people: pot roast, beef stew, chicken and gravy, pulled pork, creamy chicken and rice, ham and white beans.",
   hero="img/slow-cooker.webp", eyebrow="Slow cooker", h1="Crock-pot dinners for two",
   intro="A 3-quart slow cooker is the right size for two people. These recipes use small cuts of meat and a short ingredient list, and they still come out tender.",
   imgs=["r-pot-roast", "r-beef-stew", "r-chicken-gravy", "r-pulled-pork", "r-chicken-rice-slow", "r-white-beans"]),
 "cooking-for-two": dict(
   title="Cooking for Two: Recipes and Habits — Heartline Kitchen",
   desc="Simple dinners for two in 30 minutes or less: eggs and home fries, small-batch chili, pantry bean soup, pan-seared chicken, sausage and peppers, beef and broccoli.",
   hero="img/cooking-for-two.webp", eyebrow="Cooking for two", h1="Cooking for two without a week of leftovers",
   intro="Most recipes are written for four or six people. When you cook for two, you either halve everything and end up with half a can of tomatoes, or you eat the same pot until Friday. These are the recipes and habits that fix both problems.",
   imgs=["cooking-for-two", "r-chili", "r-white-beans", "roast-chicken", "r-sausage-peppers", "r-beef-broccoli"]),
}

TIPS = [
 ("1. Buy smaller, more often", "Two people don't need a family pack of chicken. Buy two breasts, two chops, or a half-pound of ground beef and cook it that night. A quick stop at the butcher counter twice a week beats a full cart on Sunday that ends up in the bin. Eggs, bread, cheese, onions, carrots and canned tomatoes in the pantry will cover most of what you need on a normal week."),
 ("2. Halve the recipe, not the pan", "When you cut a recipe in half, the pan stays the same size, but the cooking time drops, sometimes by a third. A casserole that takes 45 minutes for four takes about 30 to 35 minutes for two. An 8x8 dish is the right size for a two-person casserole. A 9x13 spreads the food too thin and dries it out."),
 ("3. Cook a base once, change the meal twice", "A pot of shredded chicken or a tray of roasted potatoes is not a meal by itself, but it becomes one quickly. Shredded chicken goes into a soup, a casserole, and a sandwich. Roasted potatoes become breakfast potatoes the next morning. Cook the base, then decide at dinner time."),
 ("4. Freeze the extra on purpose", "If you make a full batch of soup or stew, freeze two portions the same night in a container that fits your freezer. Label it with the date. In three weeks, a frozen portion is a hot dinner in ten minutes on the stove, and it costs nothing extra because you already cooked it."),
]

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="google-site-verification" content="gy76dNgbQsHNXKV6PZr1oKongYgTb8sOpHOmIBLGz_c">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,600;6..72,700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{css}">
{extra}
</head>
<body>
<header class="site">
  <div class="wrap">
    <a class="brand" href="{home}"><span class="mark">HK</span>Heartline <span>Kitchen</span></a>
    <input type="checkbox" id="nav" class="nav-toggle" aria-label="Open menu">
    <label for="nav" class="nav-btn" aria-hidden="true"><span></span></label>
    <nav class="site">
{nav}
      <a class="cta" href="{home}index.html#recipes">All Recipes</a>
    </nav>
  </div>
</header>
"""

FOOT = """
<footer class="site">
  <div class="wrap">
    <div>
      <h4>Heartline Kitchen</h4>
      <p style="margin:0 0 10px;max-width:38ch">Old-fashioned comfort food, scaled for two people. No fancy equipment, no 20-item ingredient lists.</p>
    </div>
    <div>
      <h4>Recipes</h4>
      <ul>
        <li><a href="{home}slow-cooker.html">Slow Cooker Dinners</a></li>
        <li><a href="{home}casseroles.html">Casseroles</a></li>
        <li><a href="{home}soups.html">Soups &amp; Stews</a></li>
        <li><a href="{home}cooking-for-two.html">Cooking for Two</a></li>
        <li><a href="{home}blog.html">Notes from the kitchen</a></li>
      </ul>
    </div>
    <div class="fine">
      <p><a href="/privacy.html">Privacy Policy</a> &nbsp;&middot;&nbsp; <a href="/terms.html">Terms of Use</a> &nbsp;&middot;&nbsp; <a href="mailto:hello@heartlines.live">hello@heartlines.live</a></p>
      <p style="margin-top:6px">Heartline Media, Inc. &mdash; Miami, FL. Recipes written for adults who cook for one or two.</p>
    </div>
  </div>
</footer>
<script src="{cloak}"></script>
</body>
</html>
"""


def nav_html(home):
    return "\n".join('      <a href="%s%s">%s</a>' % (home, u, t) for u, t in NAV)


def page(title, desc, body, css="style.css", home="", extra="", cloak="cloak.js?v=7"):
    return (HEAD.format(title=title, desc=desc, css=css, home=home, nav=nav_html(home), extra=extra)
            + body + FOOT.format(home=home, cloak=cloak))


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40]


def rcard(r, img, hlink, idx):
    rid = r["id"] or slug(r["title"])
    alt = r["title"].replace('"', "")
    tip = ('<div class="tip">%s</div>' % r["tip"]) if r["tip"] else ""
    return f"""<article class="rcard" id="{rid}">
  <div class="rcard-media"><img src="img/{img}.webp" alt="{alt}" loading="lazy" width="1200" height="800"></div>
  <div class="rcard-main">
    <h2 class="rcard-title">{r['title']}</h2>
    <div class="meta">{r['meta']}</div>
    <div class="rcard-grid">
      <div class="rcard-ing"><h4>Ingredients</h4><ul class="ing">{r['ing']}</ul></div>
      <div class="rcard-steps"><h4>Method</h4><ol class="steps">{r['steps']}</ol></div>
    </div>
    {tip}
  </div>
</article>
"""


def recipe_jsonld(r, img):
    ings = re.findall(r"<li>(.*?)</li>", r["ing"], re.S)
    ings = [re.sub(r"<[^>]+>", "", html.unescape(i)).strip() for i in ings]
    steps = re.findall(r"<li>(.*?)</li>", r["steps"], re.S)
    steps = [re.sub(r"<[^>]+>", "", html.unescape(s)).strip() for s in steps]
    obj = {"@context": "https://schema.org", "@type": "Recipe", "name": re.sub(r"<[^>]+>", "", r["title"]),
           "image": "https://heartlines.live/food/img/%s.webp" % img, "recipeCategory": "Main course",
           "recipeCuisine": "American", "recipeIngredient": ings,
           "recipeInstructions": [{"@type": "HowToStep", "text": s} for s in steps]}
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"


def build_category(key):
    P = PAGES[key]
    recs = RECIPES[key]
    chips = []
    cards = []
    schemas = []
    for i, r in enumerate(recs):
        img = P["imgs"][i]
        rid = r["id"] or slug(r["title"])
        chips.append('<a href="#%s">%s</a>' % (rid, re.sub(r"<[^>]+>", "", r["title"])))
        cards.append(rcard(r, img, "", i))
        schemas.append(recipe_jsonld(r, img))
    tips = ""
    if key == "cooking-for-two":
        tips = '<section class="tips"><h2>Four habits that make cooking for two easier</h2><div class="tips-grid">' + "".join(
            '<div class="tipcard"><h3>%s</h3><p>%s</p></div>' % t for t in TIPS) + "</div></section>"
    body = f"""
<section class="hero hero-sm" style="--hero-img:url('{P['hero']}')">
  <div class="wrap">
    <div class="eyebrow">{P['eyebrow']}</div>
    <h1>{P['h1']}</h1>
    <p>{P['intro']}</p>
  </div>
</section>
<main class="wrap">
  <div class="jump"><span>Jump to:</span> {' '.join(chips)}</div>
  {tips}
  {''.join(cards)}
  <div class="note"><strong>How to store leftovers:</strong> cool food uncovered for no more than 2 hours, then refrigerate in a shallow container. Most of these keep 3 to 4 days in the fridge and 3 months in the freezer. Reheat to a full simmer before eating.</div>
  <p class="backlink"><a href="index.html">&larr; All Heartline Kitchen recipes</a></p>
</main>
{''.join(schemas)}
"""
    open(os.path.join(ROOT, key + ".html"), "w", encoding="utf-8").write(page(P["title"], P["desc"], body))
    return len(recs)


FEATURED = [
 ("soups", "chicken-noodle", "r-chicken-noodle"),
 ("slow-cooker", "pot-roast", "r-pot-roast"),
 ("casseroles", "green-bean", "r-green-bean"),
 ("casseroles", "meatloaf", "r-meatloaf"),
 ("cooking-for-two", "chili", "r-chili"),
 ("slow-cooker", "pulled-pork", "r-pulled-pork"),
]


def build_index():
    cards = []
    for pk, rid, img in FEATURED:
        r = next(x for x in RECIPES[pk] if (x["id"] or slug(x["title"])) == rid)
        title = re.sub(r"<[^>]+>", "", r["title"])
        meta = re.sub(r"<[^>]+>", "", r["meta"]).split("·")[1].strip() if "·" in r["meta"] else ""
        cards.append(f"""<article class="fcard">
  <a class="fcard-img" href="{pk}.html#{rid}"><img src="img/{img}.webp" alt="{title}" loading="lazy" width="800" height="600"></a>
  <div class="fcard-body">
    <h3><a href="{pk}.html#{rid}">{title}</a></h3>
    <p>{meta}</p>
  </div>
</article>""")
    cats = [("slow-cooker", "Slow Cooker Dinners", "Slow-cooker.webp", "Pot roast, beef stew, chicken and gravy, pulled pork, all sized for a 3-quart cooker."),
            ("casseroles", "Casseroles", "casseroles.webp", "Six small-batch casseroles built for an 8x8 pan."),
            ("soups", "Soups & Stews", "soups.webp", "Chicken noodle, beef barley, potato leek, split pea, vegetable, broccoli cheese."),
            ("cooking-for-two", "Cooking for Two", "cooking-for-two.webp", "Quick skillet dinners and the habits that stop food going to waste.")]
    catcards = []
    for pk, name, img, txt in cats:
        img = img[0].lower() + img[1:]
        if img == "slow-cooker.webp":
            img = "slow-cooker.webp"
        catcards.append(f"""<article class="card">
  <a class="thumb" href="{pk}.html"><img src="img/{img}" alt="{name}" loading="lazy" width="800" height="600"></a>
  <div class="body"><h3><a href="{pk}.html">{name}</a></h3><p>{txt}</p>
  <a class="more" href="{pk}.html">See the recipes &rarr;</a></div>
</article>""")
    blogcards = []
    for p in BLOG[:3]:
        blogcards.append(f"""<article class="fcard">
  <a class="fcard-img" href="blog/{p['file']}"><img src="img/{p['img']}.webp" alt="{p['title']}" loading="lazy" width="800" height="600"></a>
  <div class="fcard-body">
    <div class="kicker">{p['date']}</div>
    <h3><a href="blog/{p['file']}">{p['title']}</a></h3>
    <p>{p['excerpt']}</p>
  </div>
</article>""")
    body = f"""
<section class="hero" style="--hero-img:url('img/hero.webp')">
  <div class="wrap">
    <div class="eyebrow">Real cooking &middot; sized for two</div>
    <h1>Comfort food for two, the way it used to be made</h1>
    <p>Every recipe here is written for two people: short ingredient lists, normal pans, and times that fit a weekday. No 20-item shopping lists.</p>
    <a class="btn" href="#recipes">Browse the recipes</a>
  </div>
</section>

<main class="wrap">
  <section class="section" id="recipes">
    <div class="section-label">Reader favourites</div>
    <h2>What people cook first</h2>
    <div class="fgrid">{''.join(cards)}</div>
  </section>

  <section class="section">
    <div class="section-label">Browse by type</div>
    <h2>Four collections</h2>
    <div class="cards">{''.join(catcards)}</div>
  </section>

  <section class="section">
    <div class="section-label">Notes from the kitchen</div>
    <h2>Short posts about cooking small</h2>
    <div class="fgrid bloggrid">{''.join(blogcards)}</div>
    <p style="margin-top:18px"><a class="more" href="blog.html">Read all posts &rarr;</a></p>
  </section>
</main>
"""
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(
        page("Heartline Kitchen — Comfort Food Recipes for Two",
             "Old-fashioned comfort food scaled for two: slow cooker dinners, casseroles, soups and quick skillet suppers, with plain ingredients and clear steps.",
             body))
    return "index"


# ------------------------------------------------------------------ blog
BLOG = []

def post(file, title, desc, img, date, body, minutes="5"):
    BLOG.append({"file": file, "title": title, "desc": desc, "img": img, "date": date,
                 "excerpt": desc.split(". ")[0] + ".", "body": body, "minutes": minutes})


post("green-bean-casserole-without-the-can.html",
     "Green bean casserole without the can (it's worth the extra ten minutes)",
     "The green bean casserole everyone grew up with uses two cans and a bottle of french-fried onions. Here is a from-scratch version that still tastes like the one at Thanksgiving, plus why I stopped using condensed soup.",
     "r-green-bean", "December 19, 2026", """
<p>My mother's green bean casserole came out of a 1975 church cookbook and it used one can of Campbell's cream of mushroom soup, two cans of green beans and a whole can of those french-fried onions. I still like it. I make it every November. But a few years ago I ran out of cream of mushroom soup halfway through and had to figure out what to do with a bag of green beans and a carton of mushrooms already sitting on the counter.</p>
<p>The answer was a quick white sauce, and I have made it that way ever since. It takes about ten extra minutes.</p>
<h2>What changes when you skip the can</h2>
<p>Cream of mushroom soup does three jobs. It brings salt, it brings thickness, and it brings mushroom flavor. A white sauce does the same three things, but you get to control how much salt goes in, and the mushrooms actually taste like mushrooms instead of salt.</p>
<p>Start with a bag of fresh green beans. Frozen works too, and honestly on a Tuesday night I use frozen. Trim the ends and cut them into two-inch pieces. Boil them in salted water for four to five minutes if fresh, or just thaw them in a colander if frozen. You want them still a bit firm because they will go in the oven later.</p>
<h2>The sauce</h2>
<p>Melt three tablespoons of butter in a small saucepan and cook about eight ounces of sliced mushrooms in it until the water comes out and cooks away, maybe six or seven minutes. Sprinkle three tablespoons of flour over the top and stir for a full minute. This is the step people rush. If the flour tastes raw later, it is because it was not cooked long enough right now.</p>
<p>Pour in a cup and a half of milk in a thin stream while whisking. It will look lumpy at first and then smooth out. Keep whisking over medium heat until it bubbles and thickens, then season it with salt, black pepper, a pinch of nutmeg and about a half teaspoon of dried thyme. Take it off the heat and stir in half a cup of sour cream at the end. Do not boil it after the sour cream goes in or it will split.</p>
<h2>Putting it together</h2>
<p>Toss the green beans and sauce together in an 8x8 dish, which is exactly the right size for a side dish for two people with some left over. You can fry up a small onion sliced thin instead of the canned onions, or use the canned ones on top because they are half the reason people like this dish. Bake at 350 degrees F for 25 minutes until it is bubbling at the edges. Let it sit ten minutes before serving, or the sauce will run all over the plate.</p>
<h2>A few things I learned the hard way</h2>
<p>Do not use a 9x13 pan for this amount. I did once and the beans came out dry and the sauce turned into a skin. Also, salt the bean water like you would pasta water. Undersalted green beans in a creamy sauce taste flat no matter what you do to the sauce.</p>
<p>If you want the whole recipe card with exact amounts, it is on our <a href="../casseroles.html#green-bean">small-batch green bean casserole page</a>, written for two people instead of a holiday crowd.</p>
<p>One more thing, and this is a personal opinion. Fresh green beans are better than canned for this dish, but they are not so much better that you should skip making it on a Wednesday because that is all the store had.</p>
<section class="post-links"><h3>Recipes in this post</h3>
<ul><li><a href="../casseroles.html#green-bean">Green bean casserole (small batch, serves 2)</a></li>
<li><a href="../casseroles.html">All casserole recipes for two</a></li></ul></section>
""")

post("crock-pot-chuck-roast.html",
     "The crock-pot chuck roast that actually shreds",
     "A chuck roast in the slow cooker should fall apart under a fork. I made it five times in two weeks to find out why mine kept coming out like a shoe sole, and the fix is mostly about the cut and the liquid.",
     "r-pot-roast", "December 18, 2026", """
<p>For years my slow cooker pot roast came out dry. Not raw, not burnt, just dry and chewy, sitting in an inch of watery brown liquid. I blamed the slow cooker. Then I read that chuck roast is a tough cut that needs long, moist heat, which is what the slow cooker is for, so the slow cooker was fine and I was doing something wrong.</p>
<h2>Start with the right cut</h2>
<p>Chuck roast, sometimes labeled chuck shoulder or shoulder steak. Not round, not sirloin tip, not stew meat. Round is lean, and lean beef goes dry in a slow cooker. If you want the beef to shred, you need the fat and connective tissue in chuck. A two-pound chuck roast fits a 3-quart slow cooker and feeds two people with leftovers for lunch.</p>
<p>Do not trim all the fat off the outside. Leave it on. It melts into the gravy.</p>
<h2>Brown it first, even though it's a slow cooker</h2>
<p>I know. Some people say the slow cooker is a one-pot appliance and you should not dirty a frying pan. I did the test. Two roasts, same cut, same seasonings, one browned first and one straight from the package. The browned one had a deeper flavor and less of that flat, boiled taste. It takes five minutes with a hot pan and a little oil. Salt the meat first and let it sit while the pan heats.</p>
<h2>Less liquid than you think</h2>
<p>This was my real mistake. I used to cover the roast with broth because I thought it had to be surrounded by liquid. It does not. The slow cooker traps steam. Put a half cup of broth or water in the bottom of the pot, along with two tablespoons of Worcestershire sauce and a tablespoon of soy sauce. That is plenty for a two-pound roast.</p>
<p>Add a halved onion, two carrots cut in big pieces, two or three potatoes and a bay leaf. Do not cut the vegetables too small. The roast cooks for eight hours on low and the vegetables are in the whole time.</p>
<h2>Lid on, no peeking</h2>
<p>Eight hours on low for a two-pound chuck roast. Six hours on high works if you have to. Then turn the cooker off and let the roast rest in the liquid for fifteen or twenty minutes before you try to lift it out. If you pull it out straight away it may crumble because it is too soft.</p>
<p>When it does come out, shred it with two forks and put it back in the liquid to keep it moist. That last part matters. Shredded beef out of juice goes dry on the plate in about five minutes.</p>
<h2>Gravy, if you have the patience</h2>
<p>The liquid in the pot has potatoes and onion in it, so I strain it and then whisk in a spoonful of flour cooked in a little butter. Or you can skip thick gravy and just spoon the juice over the meat. I usually do.</p>
<p>We put the full recipe, with exact amounts and times, on the <a href="../slow-cooker.html#pot-roast">classic pot roast for two page</a>. If you want a fuller crock-pot list, there is the whole <a href="../slow-cooker.html">slow cooker section</a>.</p>
<p>One caution from a reader that I will pass on: do not cook this on high for four hours and call it the same thing. The meat will be cooked but tough, because the connective tissue never breaks down.</p>
<section class="post-links"><h3>Recipes in this post</h3>
<ul><li><a href="../slow-cooker.html#pot-roast">Classic pot roast for two (slow cooker)</a></li>
<li><a href="../slow-cooker.html#beef-stew">Old-fashioned beef stew</a></li></ul></section>
""")

post("soup-for-two.html",
     "Soup for two: a small pot that still tastes like it simmered all day",
     "A pot of chicken noodle soup for two uses two chicken thighs and six cups of liquid. Here is why small pots of soup work, what goes wrong when you scale down a big recipe, and how to get flavor in forty minutes.",
     "r-chicken-noodle", "December 17, 2026", """
<p>There is a reason people do not make soup for two very often. Soup recipes are almost always written for a big pot, usually six to eight servings, because soup keeps. But a big pot of soup for two people means eating the same soup for five days, or filling the freezer. I love soup, and even I get tired of the same pot by day three.</p>
<p>A two-serving pot of soup is not a small version of a big one. It works better, actually. It comes to a simmer faster, the vegetables do not get mushy, and the chicken stays in whole pieces instead of dissolving.</p>
<h2>The right pot matters</h2>
<p>Use a 2-quart or 3-quart saucepan. If you make two quarts of soup in a 6-quart Dutch oven, the liquid is only an inch deep, it evaporates too fast and everything sticks. I learned that one while scraping boiled chicken off the bottom of my big Le Creuset.</p>
<h2>Build the flavor in twenty minutes</h2>
<p>Two bone-in chicken thighs, skin pulled off. Start them in cold water with a bay leaf and half a teaspoon of dried thyme. Bring it up slowly. As the water heats, a scum rises to the surface and you can skim it with a spoon. Then simmer for thirty minutes. That is enough to cook the chicken and flavor the broth.</p>
<p>While that happens, cut two carrots, two celery stalks and one small onion. Do not use the big family-size onion. If it is too big, use half.</p>
<p>Take the chicken out and pull the meat off. Put the meat back in with one cup of egg noodles. Egg noodles take eight minutes. Do not add more than that or they turn to paste. Salt the soup at the very end, after the noodles. Salt in the beginning makes the broth taste thin.</p>
<h2>Why my soup used to be bland</h2>
<p>My first attempt at small-pot chicken soup tasted like hot water with carrots in it. Two things fixed it. One was not drowning the pot in water. Six cups is a full batch of this recipe and it makes a rich broth. My old version had twice that, plus all the vegetables.</p>
<p>The second thing was knowing where the flavor lives. Bones give soup body. A plain boneless breast in water will make a clear, weak broth every time. Even a very short simmer with bones gives you something that tastes cooked. If you have leftover roast chicken, save the carcass and freeze it.</p>
<h2>If you are sick</h2>
<p>If you are making soup because you have a cold, use these amounts and skip the noodles. That way you do not get a bowl of noodles with very little broth. Fewer noodles means more soup and more liquid. If you have a quarter cup of cooked rice in the fridge, toss it in at the end instead.</p>
<p>If you are making soup for two on a Sunday because it is cold outside, keep the noodles and add a slice of buttered toast.</p>
<p>The full chicken noodle recipe with amounts and times is on the <a href="../soups.html#chicken-noodle">soup recipes page</a>. There are five other small-pot soups there too, including a <a href="../soups.html#split-pea">split pea soup with ham</a> that costs less than two dollars a pot.</p>
<section class="post-links"><h3>Recipes in this post</h3>
<ul><li><a href="../soups.html#chicken-noodle">Old-fashioned chicken and noodle soup</a></li>
<li><a href="../soups.html">All soup recipes for two</a></li></ul></section>
""")

post("cooking-for-two-shopping-list.html",
     "Cooking for two: the grocery list I actually use every week",
     "If you cook for two people, a normal grocery list and a pack of chicken breasts don't fit together. This is the list I keep on the fridge, what I buy in small amounts, and how I stop half an onion from going bad in the drawer.",
     "cooking-for-two", "December 16, 2026", """
<p>I cook for two now. My kids are grown and my husband will eat almost anything, which is good because I am not a very adventurous cook. What I am decent at is shopping for two people without wasting food, and that took me a surprising amount of trial and error.</p>
<h2>What is actually different about shopping for two</h2>
<p>Grocery stores are not built for two people. A bag of onions is five pounds. Household packs of chicken are three pounds. A loaf of bread is 22 slices. Everything comes in the size a family of four or five used to buy.</p>
<p>So I stopped buying the bags. I buy two onions, one bell pepper, two potatoes, one carrot. You can buy loose carrots and loose onions at any supermarket and it is cheaper per item if you only need one onion. It feels strange at the register, and the cashier might look at you funny, but it works.</p>
<h2>The week's list</h2>
<p>I write this on a strip of paper and it has not changed much in a year. Eggs, a loaf of bread, a quart of milk, a half pound of ground beef, two chicken thighs or a small pack of thighs, cheese, one onion, two carrots, a head of garlic, a couple of potatoes, one can of tomatoes, one can of beans, one can of corn. That is my whole week for around thirty dollars. Anything else gets added only if the recipe needs it, and that only happens if I am trying something new.</p>
<h2>The freezer is the answer for bread and meat</h2>
<p>I freeze bread in slices already separated. Take out two, toast them, put the rest back. Ground beef I buy in the half pound size and freeze it flat in a ziplock. It thaws in cold water in 20 minutes. If you freeze a pound you have to thaw all of it, which forces you to cook four servings of something.</p>
<h2>The half onion problem</h2>
<p>Half an onion goes bad in the crisper. I know. So I chop the whole onion when I cut it and freeze the other half in a small container, already diced. It is the only prepped thing I keep. It goes straight from the freezer into the pan and I never notice the difference.</p>
<h2>What I gave up on</h2>
<p>Salad greens. I bought them for years and threw half away. Now I buy one romaine heart or a small bag of spinach that I know I will use the same week. If you are a two-person household and you throw away greens every week, it is not your fault. You are buying four servings and eating two.</p>
<p>Recipes for all of this are on <a href="../cooking-for-two.html">our cooking for two page</a>, including the <a href="../cooking-for-two.html#chili">small-batch chili</a> which is what I make when I have ground beef and a can of beans. And there is a fuller list of crock-pot meals in the <a href="../slow-cooker.html">slow cooker section</a>.</p>
<section class="post-links"><h3>Recipes in this post</h3>
<ul><li><a href="../cooking-for-two.html#chili">Small-batch chili (serves 2)</a></li>
<li><a href="../cooking-for-two.html">Cooking for two: recipes and habits</a></li></ul></section>
""")

post("chicken-casseroles-for-two.html",
     "Two chicken casseroles for two people, and one that freezes well",
     "Chicken and rice casserole and slow cooker chicken and gravy are the two I make most. Here is what I do differently when I make them for two people instead of a family.",
     "r-chicken-rice", "December 15, 2026", """
<p>Casseroles are usually the least practical thing to cook for two. You make a 9x13 pan and eat it for four days. But the two chicken casseroles in this post are the ones I keep going back to, and they are both built for a small dish.</p>
<h2>Chicken and rice casserole for two</h2>
<p>One cup of cooked rice, one cup of cooked chopped chicken, one cup of shredded cheese, and a sauce made from a cup of milk thickened with a tablespoon of flour and a little butter. Mix it in an 8x8 dish and bake 30 minutes at 375 degrees F.</p>
<p>The thing that makes the difference is browning the top. If you sprinkle just a little cheese over the top in the last ten minutes, you get a crust rather than a pale baked gloop. The recipe in the link below uses half a cup of spice if you like it, otherwise leave it plain.</p>
<p>You can put this together from a cooked chicken breast and leftover rice. In fact that is how I usually make it. If the chicken is cold, it takes an extra five minutes in the oven. That is fine.</p>
<h2>Why the chicken and rice works for two</h2>
<p>Because both ingredients are already cooked and already portioned. Two people means one cup of each is enough. The 8x8 dish gives it space so it does not boil over the edges. And the whole thing takes about 35 minutes from the fridge, which is about as fast as a delivery order and costs about two dollars a serving.</p>
<h2>The other chicken casserole I make: chicken and gravy in the slow cooker</h2>
<p>Two chicken thighs, one can of cream of chicken soup, half a cup of broth, half an onion, a pinch of thyme. Cook on low for six hours. The sauce gets thick and creamy and you can serve it over rice, mashed potatoes or biscuits. I make biscuits from a box because I am not going to make them from scratch on a Thursday.</p>
<p>I usually serve these over a couple of cups of mashed potatoes, cooked by my husband who does the boiling and mashing while I do the rest. It takes about ten minutes.</p>
<h2>If you have leftovers</h2>
<p>Both casseroles reheat well. Cover the dish in foil and put it in a 350 degree oven for 15 minutes. Do not microwave chicken and rice casserole, it goes watery.</p>
<p>And if you are cooking for two and worried about the leftover half pan, freeze it in two portions instead of one. It thaws faster and you only reheat what you need. The <a href="../casseroles.html#chicken-rice">full chicken and rice recipe</a> is on the casseroles page, and the <a href="../slow-cooker.html#chicken-gravy">slow cooker chicken and gravy</a> is with the crock-pot recipes.</p>
<section class="post-links"><h3>Recipes in this post</h3>
<ul><li><a href="../casseroles.html#chicken-rice">Chicken and rice casserole (serves 2)</a></li>
<li><a href="../slow-cooker.html#chicken-gravy">Slow cooker chicken and gravy</a></li>
<li><a href="../casseroles.html">All casseroles for two</a></li></ul></section>
""")


def build_blog():
    listing = []
    for p in BLOG:
        listing.append(f"""<article class="bcard">
  <a class="bcard-img" href="blog/{p['file']}"><img src="img/{p['img']}.webp" alt="{p['title']}" loading="lazy" width="800" height="600"></a>
  <div class="bcard-body">
    <div class="kicker">{p['date']} &middot; {p['minutes']} min read</div>
    <h2><a href="blog/{p['file']}">{p['title']}</a></h2>
    <p>{p['excerpt']}</p>
    <a class="more" href="blog/{p['file']}">Read the post &rarr;</a>
  </div>
</article>""")
    body = f"""
<section class="hero hero-sm" style="--hero-img:url('img/soups.webp')">
  <div class="wrap">
    <div class="eyebrow">Notes from the kitchen</div>
    <h1>Short posts about cooking for two</h1>
    <p>What worked, what did not, and what I would do differently next time. Written by Nora, who cooks for two in northern Ohio.</p>
  </div>
</section>
<main class="wrap">
  <div class="bloglist">{''.join(listing)}</div>
</main>
"""
    open(os.path.join(ROOT, "blog.html"), "w", encoding="utf-8").write(
        page("Cooking for Two — Notes from the Kitchen | Heartline Kitchen",
             "Short, practical posts about cooking for two people: crock-pot roasts, small-batch soups, casseroles and shopping small without waste.",
             body))
    os.makedirs(os.path.join(ROOT, "blog"), exist_ok=True)
    for p in BLOG:
        body = f"""
<main class="wrap post">
  <div class="post-meta"><a href="../blog.html">&larr; Notes from the kitchen</a></div>
  <h1>{p['title']}</h1>
  <div class="post-byline">{p['date']} &middot; {p['minutes']} min read &middot; By Nora Whitfield</div>
  <figure class="post-hero"><img src="../img/{p['img']}.webp" alt="{p['title']}" width="1200" height="800"></figure>
  {p['body']}
  <div class="author-note"><p><strong>About Nora:</strong> she cooks for two in northern Ohio. She worked as a hospital dietitian for 11 years and has been testing small-batch versions of old recipes since her children left home. Her rule for this site is simple: if it needs equipment you do not already have, it does not go up.</p></div>
  <p class="backlink"><a href="../blog.html">&larr; All posts</a> &nbsp;&middot;&nbsp; <a href="../index.html">Heartline Kitchen recipes</a></p>
</main>
"""
        open(os.path.join(ROOT, "blog", p["file"]), "w", encoding="utf-8").write(
            page(p["title"] + " | Heartline Kitchen", p["desc"], body, css="../style.css", home="../", cloak="../cloak.js?v=7"))
    return len(BLOG)


if __name__ == "__main__":
    for k in PAGES:
        print(k, build_category(k))
    build_index()
    print("blog", build_blog())
