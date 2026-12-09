import html, json, os, sys, glob, datetime

# Usage:  python3 build.py [https://your-site-url]
# With a URL: adds canonical tags, absolute social-preview images, breadcrumbs,
# sitemap.xml and robots.txt. Without one, those parts are skipped.
SITE = sys.argv[1].strip().rstrip("/") if len(sys.argv) > 1 else ""
if SITE and not SITE.startswith("http"):
    SITE = "https://" + SITE
TODAY = datetime.date.today()
UPDATED = TODAY.strftime("%B %Y")
ORG_DESC = "Avalon Initiative is a PvX-Role Play, Immersion Based, and Interactive Organization in Star Citizen."

DISCORD = "https://discord.gg/avaloninitiative"
SPECTRUM = "https://robertsspaceindustries.com/spectrum/community/AVALONINIT"
FOOT = ("All content on this site is owned by Avalon Initiative or is property of Cloud Imperium Games (CIG)/Star Citizen. "
        "Please support the official game.")
FOOT3 = f'Last updated: <time datetime="{TODAY.strftime("%Y-%m")}">{UPDATED}</time>'
FOOT2 = "This is an unofficial Star Citizen fan organization site and is not affiliated with the Cloud Imperium group of companies."

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Electrolize&family=Titillium+Web:ital,wght@0,400;0,600;1,400&display=swap">')

SCRIPT = """<script>
function imgFallback(i){var e=['jpg','png','webp','gif'],m=i.src.match(/\\.(jpg|png|webp|gif)(\\?|$)/),n=m?e.indexOf(m[1])+1:e.length;
if(n<e.length){i.src=i.src.replace(/\\.(jpg|png|webp|gif)(\\?.*)?$/,'.'+e[n]);}else{i.onerror=null;i.remove();}}
document.addEventListener('DOMContentLoaded',function(){var b=document.querySelector('.menu-toggle'),n=document.getElementById('site-nav');
if(b&&n){b.addEventListener('click',function(){var o=n.classList.toggle('open');b.setAttribute('aria-expanded',o);});}});
</script>"""

def img(name, alt="", cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<img{c} src="assets/{name}.jpg" alt="{html.escape(alt)}" loading="lazy" onerror="imgFallback(this)">'

def nav_html(active):
    def a(href, text, key):
        cur = ' aria-current="page"' if active == key else ""
        return f'<a href="{href}"{cur}>{text}</a>'
    org_cls = " is-active" if active in ("org", "survey", "defense", "logistics") else ""
    subs = "".join(f'<li>{a(h, t, k)}</li>' for h, t, k in [
        ("survey-corps.html", "Survey Corps", "survey"),
        ("defense-force.html", "Defense Force", "defense"),
        ("logistics-division.html", "Logistics Division", "logistics")])
    return f'''<nav id="site-nav" aria-label="Main">
      <ul>
        <li>{a("index.html", "Home", "home")}</li>
        <li>{a("our-story.html", "Our Story", "story")}</li>
        <li class="has-sub{org_cls}">{a("org-structure.html", "Org Structure", "org")}
          <ul class="sub">{subs}</ul></li>
        <li>{a("contact.html", "Contact", "contact")}</li>
        <li class="nav-cta"><a class="btn" href="{DISCORD}">Join Discord</a></li>
      </ul>
    </nav>'''

def asset_ext(name):
    for ext in ("jpg", "png", "webp", "gif"):
        if os.path.exists(f"assets/{name}.{ext}"):
            return ext
    return "jpg"

def ldjson(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"

PAGES = []  # (file, is_indexable)

def page(fname, title, desc, active, body, og="hero", crumbs=None, ld=None, noindex=False):
    if fname == "index.html":
        full = "Avalon Initiative | Star Citizen Roleplay Organization"
    elif fname == "404.html":
        full = "Page not found | Avalon Initiative"
    else:
        full = f"{title} | Avalon Initiative"
    path = "" if fname == "index.html" else fname
    head = []
    robots = "noindex,follow" if noindex else "index,follow,max-image-preview:large"
    head.append(f'<meta name="robots" content="{robots}">')
    head.append(f'<meta name="description" content="{html.escape(desc)}">')
    head.append('<link rel="icon" type="image/svg+xml" href="favicon.svg">')
    if SITE:
        if fname == "404.html":
            head.insert(0, f'<base href="{SITE}/">')
        else:
            head.append(f'<link rel="canonical" href="{SITE}/{path}">')
            head.append(f'<meta property="og:url" content="{SITE}/{path}">')
    head += [f'<meta property="og:title" content="{html.escape(full)}">',
             f'<meta property="og:description" content="{html.escape(desc)}">',
             '<meta property="og:type" content="website">',
             '<meta property="og:site_name" content="Avalon Initiative">',
             '<meta property="og:locale" content="en_US">']
    if SITE:
        ogu = f"{SITE}/assets/{og}.{asset_ext(og)}"
        head += [f'<meta property="og:image" content="{ogu}">',
                 '<meta property="og:image:alt" content="Avalon Initiative, a Star Citizen organization">',
                 '<meta name="twitter:card" content="summary_large_image">',
                 f'<meta name="twitter:image" content="{ogu}">']
    else:
        head.append('<meta name="twitter:card" content="summary">')
    blocks = list(ld or [])
    if SITE and crumbs:
        items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"}]
        for i, (n, f) in enumerate(crumbs, 2):
            items.append({"@type": "ListItem", "position": i, "name": n, "item": f"{SITE}/{f}"})
        blocks.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items})
    ldhtml = "\n".join(ldjson(b) for b in blocks)
    if not noindex:
        PAGES.append(fname)
    out = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full)}</title>
{chr(10).join(head)}
<meta name="theme-color" content="#060a11">
{FONTS}
<link rel="stylesheet" href="style.css">
{ldhtml}
{SCRIPT}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="bar">
    <a class="brand" href="index.html"><span class="mark" aria-hidden="true"></span>Avalon Initiative</a>
    <button class="menu-toggle" aria-expanded="false" aria-controls="site-nav">Menu</button>
    {nav_html(active)}
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <p>{FOOT}</p>
  <p>{FOOT2}</p>
  <p>{FOOT3}</p>
</footer>
</body>
</html>
'''
    open(fname, "w", encoding="utf-8").write(out)

def divisions():
    return '''<div class="divisions">
      <a href="survey-corps.html"><strong>Survey Corps</strong><em>Explore</em></a>
      <a href="defense-force.html"><strong>Defense Force</strong><em>Protect</em></a>
      <a href="logistics-division.html"><strong>Logistics Division</strong><em>Inspire</em></a>
    </div>'''


FAQ = [
 ("What is the Avalon Initiative?",
  "Avalon Initiative is a PvX-Role Play, Immersion Based, and Interactive Organization in Star Citizen. We are a lawful organization with paths to fit most playstyles."),
 ("What does PvX mean?",
  "PvX stands for player versus everything: both player-versus-player (PvP) and player-versus-environment (PvE) gameplay."),
 ("What divisions does Avalon Initiative have?",
  "Avalon is organized into three divisions. The Survey Corps explores and handles science-driven endeavors, the Defense Force protects the Initiative as its frontier militia, and the Logistics Division is the financial backbone of the organization, with sub-divisions for reclamation, homestead building, mining, hauling, and org support."),
 ("Is Avalon Initiative a lawful organization?",
  "Yes. Avalon Initiative is a lawful organization with paths to fit most playstyles."),
 ("What is the Avalon Initiative's mission?",
  "To Locate, Settle, and Develop an outpost on the borders of UEE space from which expeditions of a scientific, military, and economic nature can be launched."),
 ("What is the UEES Avalon?",
  "The UEES Avalon is an Anvil Carrack military-classed pathfinder and the symbolic and perpetual flagship of the Avalon Initiative."),
 ("How do I join the Avalon Initiative?",
  "Apply through our Spectrum organization page and join our Discord server to meet the crew."),
]
FAQ_LD = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q,
                          "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
ORG_LD = {"@context": "https://schema.org", "@type": "Organization", "name": "Avalon Initiative",
          "description": ORG_DESC, "sameAs": [DISCORD, SPECTRUM], "knowsAbout": ["Star Citizen"]}
if SITE:
    ORG_LD["url"] = SITE + "/"
SITE_LD = {"@context": "https://schema.org", "@type": "WebSite", "name": "Avalon Initiative", "description": ORG_DESC}
if SITE:
    SITE_LD["url"] = SITE + "/"
FAQ_HTML = "".join(f"<div class=\"faq-item\"><h3>{html.escape(q)}</h3><p>{html.escape(a)}</p></div>" for q, a in FAQ)

# ---------------- Home (Avalon Initiative) ----------------
page("index.html", "Avalon Initiative",
     ORG_DESC + " Explore, protect, and inspire.", "home", ld=[ORG_LD, SITE_LD, FAQ_LD], body=f'''
  <section class="hero">
    {img("hero", "Avalon Initiative banner")}
    <div class="hero-text">
      <p class="kicker">Star Citizen Organization</p>
      <h1>Avalon Initiative</h1>
      <p class="tagline">Explore. Protect. Inspire.</p>
      <p class="cta-row"><a class="btn btn-solid" href="{SPECTRUM}">Apply on Spectrum</a> <a class="btn" href="{DISCORD}">Join Discord</a></p>
    </div>
  </section>
  <div class="wrap">
  <section id="who-are-we">
    <h2>Who are we?</h2>
    <p>Avalon Initiative is a PvX-Role Play, Immersion Based, and Interactive Organization. We are a lawful organization with paths to fit most playstyles. We strive to bring an immersive and empowering experience for every mission, landing, encounter, trade, bounty, and exploratory endeavor. Avalon Initiative experiences every part of the game while aiming to provide a fun and enriching environment for new and familiar citizens to call home.</p>
  </section>
  <section id="our-story">
    <h2>Our story (at a glance)</h2>
    <p>The Avalon Initiative was founded in the year 2948 as part of a UEE program to establish an outpost on the very edge of UEE space from which exploration, economic, research, and even military expeditions into deep space could be launched.</p>
    <p>A select senate committee along with UEE navy sponsors, thus commissioned several independent personnel to man the initiative. Now the Avalon Initiative is manned by brave explorers, traders, and defenders with one unified goal: Finding Avalon. <a href="our-story.html">Read the full story.</a></p>
    <div class="gallery">{img("home-1", "Avalon Initiative promotional image")}{img("home-2", "Avalon Initiative promotional image")}</div>
  </section>
  <section id="mission">
    <h2>Our mission and vision</h2>
    <div class="two-col">
      <div class="panel"><h3>Mission</h3><p>The mission of the Avalon Initiative is to Locate, Settle, and Develop an outpost on the borders of UEE space from which expeditions of a scientific, military, and economic nature can be launched to further the reach of the UEE against new and existing threats.</p></div>
      <div class="panel"><h3>Vision</h3><p>It is our vision that the Avalon Initiative will unite the adventurous spirits of the UEE through the development of a self-sustainable, highly defendable, and strategically located outpost in the farthest reaches of UEE space that will unlock opportunities never seen before for the advancement of humankind.</p></div>
    </div>
  </section>
  <section id="offer">
    <h2>What we offer</h2>
    <ul class="chevrons">
      <li>Open, honest, and transparent leadership.</li>
      <li>Over 10 years of experience in previous MMOs</li>
      <li>A story-driven and player-focused org.</li>
      <li>An opportunity for you, the player, to be a founding member of an immersive, growing, and active community.</li>
      <li>Multiple paths (Divisions) to fit your playstyle.</li>
      <li>Progression within the Initiative for outstanding members.</li>
    </ul>
    {divisions()}
  </section>
  <section id="future">
    <h2>Our future</h2>
    <ul class="chevrons">
      <li>Construct a self-sustainable and planet-side outpost located in fringe space.</li>
      <li>Become an influential and a leading Org in our area.</li>
      <li>Explore and chart the unknown during expeditions launched from the outpost.</li>
      <li>Facilitate all playstyles through the use of the outpost as a hub for the organization.</li>
      <li>Build a PvX-ready defense force to protect the Outpost and the Initiative's interests.</li>
    </ul>
    <div class="gallery">{img("home-3", "Avalon Initiative promotional image")}{img("home-4", "Avalon Initiative promotional image")}</div>
  </section>
  <section id="how-to-join" class="join">
    {img("join-bg", "", "join-bg")}
    <div class="join-copy">
      <h2>How to join</h2>
      <p>Ready to call Avalon home? Apply through our Spectrum organization page, then join our Discord to meet the crew and hang out.</p>
    </div>
    <div class="join-grid">
      <div class="panel"><h3><a href="{DISCORD}">Avalon Initiative Discord</a></h3><p>Refer your friends and hangout!</p></div>
      <div class="panel"><h3><a href="{SPECTRUM}">Avalon Initiative Spectrum</a></h3><p>Apply and join the verse!</p></div>
    </div>
  </section>
  <section id="faq">
    <h2>Frequently asked questions</h2>
    <div class="faq">{FAQ_HTML}</div>
  </section>
  </div>''')

# ---------------- Our Story ----------------
story = [
 "There was once a dream… That humanity looked up into the stars and wondered, are we alone? What is out there? Can we find a new home? The answer came, but we lost sight of that ambition. We forgot the nature of our resolve: To Explore, To Discover, To Find Home. That’s how it all began.",
 "The year is 2948, gone are the days of endless exploration, the UEE has expanded and stagnated time and again. Many civilians within the UEE have grown disillusioned with the government’s ability to both care for and inspire them.",
 "Thus, an idea was formed deep in the chambers of the UEE Senate, only spoken about in hushed whispers. “What if the empire brought humankind back to its roots?” Finally, a lone Senator was brave enough to say what everyone else was thinking. “The empire needs to grow again, we can’t allow ourselves to succumb to stagnation lest we end up like the earth rulers of old!” After much deliberation in a closed-door Senate committee, it was there, on the political battlefield that the Avalon Initiative was born. What was discussed remains a mystery to many, but one thing became clear. Who we are.",
 "The Avalon Initiative is a UEE program to establish a thriving outpost at the very edge of UEE space. Why? To prove that it can be done. We are here to bring humankind back to its roots. To Explore, Protect, and Inspire. To bring the promise and inspiration of home to the furthest reaches of space.",
 "Late in 2948, the senate committee convened once more and selected the individual who would be responsible for bringing Avalon to the UEE. Not yet enjoying an official sanction, the Commander was limited to recruiting a core group of individuals who believed enough in bringing the promise of Avalon to the frontier.",
 "In 2949, the Avalon Initiative was granted an official sanction from the UEE. Its Mission: Locate, Settle, and Develop a highly defendable, self-sustainable, and strategically located outpost in the furthest reaches of UEE space from which expeditions of a scientific, military, and economic nature can begin. Not wasting any time, the Initiative got to work.",
 "The Stanton system was chosen as the Initiatives base of operations for phase 1 testing due to its diverse planets and the large number of independent individuals it houses. In early 2950, the first expedition of phase 1 testing began on the planet of MicroTech where the Initiative tested the first iteration of its Outpost Identification, Survey, and Reconnaissance process.",
 "The year is now 2952, the Avalon Initiative is confident that phase 1 testing has been a success and plans to proceed to the more dangerous phase 2 later this year in the Pyro system...",
]
ship = [
 "First commissioned for the Chronos Initiative in 2863 CE, the UEES Avalon is an Anvil Carrack military-classed pathfinder and was tasked with mapping out the newly discovered system as part of the UEE Navy’s 18th Battle Fleet. The vessel underwent a successful nine year operation under Captain Percival J. Calvestus and his crew, who’s objective was later declassified as “Project Archangel” by Imperator Corbyn Salehi in 2872 CE. Highly regarded as “humanity’s greatest achievement”, the outcome of this initiative saw the Avalon and its crew as highly decorated and recognized for helping create and sustain a foothold for the UEE in the Chronos System. After an official “mission complete”, the Avalon was ordered to return to the Kellog System as its final MO…",
 "The fate of the crew is still unknown to this day, but what is known is the Avalon and its crew would not rendezvous with the rest of the fleet. A rescue and recovery mission was initiated in an attempt to locate the missing ship but to no avail the Avalon would remain lost to the relentless passage of time and space for seventy-three years.",
 "According to an official report provided by two F7C-S pilots patrolling the outskirts of planet Schwester, the Avalon was rediscovered in a frozen derelict status without its crew. Due to the ship’s role during the Chronos Initiative, the Avalon was initially ordered to be investigated and scrapped at the UEE Navy’s MacArthur Shipyards within the Killian System. In an odd turn of fate, the attack on Vega II on November 10th 2945 CE by the Vanduul officially began the Vanduul War, which spared the historic ship from being melted down. UEE naval and government officials thought it more cost effective to have the ship restored and repurposed to combat the encroaching Vanduul threat.",
 "Retrofitted and updated to modern standards, the Avalon was once again ready for active duty among the stars. In an attempt to find a captain and crew to stock the ship to maximum efficiency, the rapid recruitment and resurgence of war left the ship empty as many leaving the academy had aspired to be on ships with non-controversial histories as the Avalon.",
 "It would not be not until the mid-months of 2948 CE that the UEES Avalon was officially reassigned to a prospective new captain and great-grandson to the late Percival J. Calvestus, Jericho P. Calvestus. Coming from a political and military legacy as well as reaching top marks within the navy in his early years, Captain Calvestus was entrusted with the UEES Avalon to embark on a new initiative. The Avalon Initiative.",
 "The year is now 2952. Jericho Calvestus, now Commander, now leads a UEE sponsored operation to extend the reaches of the United Earth Empire whose initiative has surpassed the boundaries of a single ship but instead has broadened its focus to explore new worlds, protect its interests, and inspire more to join its cause.",
 "Today, the UEES Avalon serves as the symbolic and perpetual flagship of the Avalon Initiative and is headed by Commander Jericho P. Calvestus and its crew. The legacy lives on…",
]
page("our-story.html", "Our Story",
     "The story of the Avalon Initiative, a UEE program to establish an outpost on the edge of UEE space, and of its flagship, the UEES Avalon.", "story", f'''
  <div class="wrap">
  <h1 class="page-title">Our Story</h1>
  <section class="lore">
    {"".join(f"<p><em>{p}</em></p>" for p in story)}
    <div class="gallery">{img("story-1", "Avalon Initiative story artwork")}{img("story-2", "Avalon Initiative story artwork")}</div>
  </section>
  <section class="lore" id="uees-avalon">
    <h2>The UEES Avalon</h2>
    <div class="panel spec"><p><strong>Make and Manufacturer:</strong> Carrack; Anvil Aerospace (ANVL)<br><strong>Role:</strong> Expedition<br><strong>Size:</strong> Large<br><strong>Complementary vehicles:</strong> C8 Pisces, Ursa</p></div>
    {"".join(f"<p><em>{p}</em></p>" for p in ship)}
  </section>
  </div>''', og="story-1", crumbs=[("Our Story", "our-story.html")])

# ---------------- Org structure ----------------
page("org-structure.html", "Org Structure & Divisions", "How the Avalon Initiative is organized: the Survey Corps, Defense Force, and Logistics Division of this Star Citizen organization.", "org", f'''
  <div class="wrap">
  <h1 class="page-title">Org Structure &amp; Divisions</h1>
  <p class="lede">Where are you?</p>
  <p>The Avalon Initiative Organization Structure is built on the principles of balance, cooperation, and purpose. As more and more gameplay opportunities come online within the Star Citizen Verse', the necessity for providing an environment for our members to make their own will become more paramount.</p>
  <p>The implications for Roleplay are extremely important! We encourage the natural progression of gameplay and passive passion for certain roles so at no point does your involvement within Avalon Initiative feel like a job, but instead part of YOU!</p>
  {img("org-1", "Avalon Initiative organization structure", "wide")}
  {divisions()}
  </div>''', og="org-1", crumbs=[("Org Structure", "org-structure.html")])

# ---------------- Survey Corps ----------------
page("survey-corps.html", "Survey Corps", "The Survey Corps is the Avalon Initiative's exploration and science division in Star Citizen: researchers and pathfinders.", "survey", f'''
  <div class="wrap">
  {img("survey-1", "Survey Corps banner", "wide")}
  <h1 class="page-title">The Survey Corps</h1>
  <p>Established as the heart and soul of the Avalon Initiative and manned by the finest researchers and pathfinders, the Survey Corps is responsible for the Initiatives explorative and science driven endeavors. These distinguished personnel maintain the undying pursuit of a better tomorrow, supported by the intellectual and navigational prowess imperative to weave a path toward a greater purpose and destiny.</p>
  {img("survey-2", "Survey Corps in Star Citizen", "wide")}
  <p><a href="org-structure.html">Back to Org Structure &amp; Divisions</a></p>
  </div>''', og="survey-1", crumbs=[("Org Structure", "org-structure.html"), ("Survey Corps", "survey-corps.html")])

# ---------------- Defense Force ----------------
mission = ["I am a member of the Avalon Defense Force","I am a pilot, a marine, and a lawman","I will defend the Initiative and her people, from all enemies both foreign and domestic","I will uphold law, order, and unity of the Colony","I will protect the citizen","I will perform my duties to the best of my abilities, and follow all lawful orders","I will perform combat operations against the enemies of the Initiative, and if called upon by the UEE or Civilian Defense Force, prepare for war","I am the first, last, and only true defense of Avalon","I am the sword and shield","I am the Defense Force"]
page("defense-force.html", "Defense Force", "The Avalon Initiative Defense Force is the frontier militia of this Star Citizen organization. Read its mission statement and about its fleet.", "defense", f'''
  <div class="wrap">
  <figure>{img("df-1", "DF Forces Landing at Jumptown")}<figcaption>DF Forces Landing at Jumptown</figcaption></figure>
  <h1 class="page-title">The Defense Force</h1>
  <p>Recognized as the symbolic sword and shield as well as the official frontier militia of the Avalon Initiative, the Defense Force serves as a garrisoned force for good in the Initiative’s conquest for expansion and exploration. Under the militaristic sponsorship of the UEE, the AI Defense Force is well equipped to pursue those special interests that help support a free and strong colonial endeavor.</p>
  <div class="gallery gallery-3">
    <figure>{img("df-2", "Defense Force crewing up at a moment's notice")}<figcaption>Crewing up at a moment's notice</figcaption></figure>
    <figure>{img("df-3", "Defense Force arsenal")}<figcaption>What's up your Arsenal?</figcaption></figure>
    <figure>{img("df-4", "Defense Force running day time operations")}<figcaption>Running day time operations</figcaption></figure>
  </div>
  <h2>Defense Force Mission Statement</h2>
  <blockquote>{"".join(f"<p><em>{l}</em></p>" for l in mission)}</blockquote>
  {img("df-5", "Defense Force fleet", "wide")}
  <h2>The Defense Force Fleet</h2>
  <p>As the Avalon Initiative's Defense Force fleet continues to grow, our mission and opportunity to carry out and protect our special interests will expand as well.</p>
  <p>Our entire fleet is set up to be configurable in very specific situations so that we are always prepared to defend and respond at at any given moment.</p>
  <p><a href="org-structure.html">Back to Org Structure &amp; Divisions</a></p>
  </div>''', og="df-1", crumbs=[("Org Structure", "org-structure.html"), ("Defense Force", "defense-force.html")])

# ---------------- Logistics ----------------
SUBDIVS = [
 ("Reclamation", "Salvaging",
  "Nothing is wasted in the black. Reclamation crews recover wrecks, derelicts, and scrap from across the verse, stripping them for materials and returning their value to the Initiative's coffers."),
 ("Homestead", "Base Building",
  "The Initiative's mission is to settle the frontier, and Homestead lays the foundation. Its builders design, construct, and maintain the bases and outposts that give Avalon a place to call home."),
 ("Mining", "Industry",
  "The raw materials of the Initiative's growth come from the ground and the asteroid fields. Mining crews extract the resources that fuel industry, construction, and the Initiative's bottom line."),
 ("Hauling", "Cargo &amp; People-Moving",
  "Hauling keeps the Initiative moving. Its pilots carry cargo, supplies, and personnel between stations, outposts, and landing zones, making sure the right people and the right goods arrive where they are needed."),
 ("Org Support", "Overall Support",
  "Behind every operation stands a team keeping the Initiative running. Org Support serves the whole organization, backing every division and every member with the resources, coordination, and funding they need to carry out their missions."),
]
sub_cards = "".join(f'<div class="panel subdiv"><h3>{n}</h3><p class="sub-label">{l}</p><p>{d}</p></div>' for n, l, d in SUBDIVS)
page("logistics-division.html", "Logistics Division",
     "The Avalon Initiative Logistics Division is the financial backbone of this Star Citizen organization, with sub-divisions for reclamation, homestead building, mining, hauling, and org support.",
     "logistics", f'''
  <div class="wrap">
  <figure>{img("logistics-1", "Logistics Division banner")}<figcaption>Price and principle at its pinnacle</figcaption></figure>
  <h1 class="page-title">The Logistics Division</h1>
  <p>Recognized as the financial backbone of the Avalon Initiative, the Logistics Division keeps the credits flowing and the colony growing. Every ship fueled, every outpost raised, and every expedition outfitted traces back to the work of its crews. Under the sponsorship of the UEE, the Logistics Division is well equipped to turn raw opportunity into the funding, materials, and infrastructure that make a free and self-sustaining colonial endeavor possible.</p>
  <p>Whether pulling a derelict from the black, laying the foundation of a new homestead, cracking open an asteroid, or moving cargo and colonists across the verse, our members carry the Initiative's economy on their shoulders. To bring order to that work, the Division is organized into five sub-divisions, each with its own focus.</p>
  <h2>Logistics Sub-Divisions</h2>
  <div class="subdivs">{sub_cards}</div>
  <figure>{img("logistics-2", "A red and black Ironclad freighter beside a station in an asteroid field")}<figcaption>A Logistics Division Ironclad</figcaption></figure>
  <h2>Powering the Initiative</h2>
  <p>As the Avalon Initiative grows, so will the work of the Logistics Division. Whether your passion is flying hauls, cutting through wrecks, or building the next outpost, there is a place for you here, and a path to lead within it.</p>
  <p class="cta-row"><a class="btn btn-solid" href="{SPECTRUM}">Apply on Spectrum</a> <a class="btn" href="{DISCORD}">Join Discord</a></p>
  <p><a href="org-structure.html">Back to Org Structure &amp; Divisions</a></p>
  </div>''', og="logistics-1", crumbs=[("Org Structure", "org-structure.html"), ("Logistics Division", "logistics-division.html")])

# ---------------- Contact ----------------
team = [("Jericho","Co-Founder / Avalon Initiative Lead","Jericho#7037"),("Riji","Co-Founder","Riji#6431"),("Thatbright","Co-Founder / Team Admin","Thatbright#1003"),("Cruxx","Co-Founder / Team Admin","Cruxx#4512"),("Badkamikaze","Co-Founder / Team Admin","Badkamikaze#9625"),("FishGod","Co-Founder / Team Admin","FishGod#4468"),("Blood Rose","Lead Artist / Team Admin","Blood Rose#7431")]
cards = "".join(f'<li class="member">{img(f"team-{i+1}", n)}<strong>{n}</strong><span>{r}</span><span class="tag">{t}</span></li>' for i,(n,r,t) in enumerate(team))
page("contact.html", "Contact", "Meet the Avalon Initiative lead team and find out how to reach the organization on Discord and Spectrum.", "contact", f'''
  <div class="wrap">
  <h1 class="page-title">Contact</h1>
  <h2>Meet the lead team</h2>
  <ul class="team">{cards}</ul>
  <p class="cta-row"><a class="btn btn-solid" href="{DISCORD}">Join Discord</a> <a class="btn" href="{SPECTRUM}">Visit Spectrum</a></p>
  </div>''', og="team-1", crumbs=[("Contact", "contact.html")])


# ---------------- extras ----------------
open("favicon.svg", "w", encoding="utf-8").write(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#060a11"/>'
    '<path d="M16 6 26 26H6z" fill="#3cc8ff"/></svg>\n')

page("404.html", "Page not found", "This page could not be found.", "none", f'''
  <div class="wrap">
  <h1 class="page-title">Page not found</h1>
  <p>That page doesn&#8217;t exist. Head back to the <a href="index.html">Avalon Initiative home page</a> or meet the <a href="contact.html">lead team</a>.</p>
  </div>''', noindex=True)

if SITE:
    urls = "".join(
        f"  <url><loc>{SITE}/{'' if f == 'index.html' else f}</loc><lastmod>{TODAY.isoformat()}</lastmod></url>\n"
        for f in PAGES)
    open("sitemap.xml", "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
    open("robots.txt", "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    host = SITE.split("//", 1)[1].split("/")[0]
    if not host.endswith("github.io"):
        open("CNAME", "w", encoding="utf-8").write(host + "\n")   # tells GitHub Pages the custom domain
    print("Built with site URL:", SITE, "(canonical tags, sitemap.xml, robots.txt, CNAME written)")
else:
    for f in ("sitemap.xml", "robots.txt"):
        if os.path.exists(f):
            os.remove(f)
    print("Built without a site URL. Re-run as: python3 build.py https://your-site-url")
