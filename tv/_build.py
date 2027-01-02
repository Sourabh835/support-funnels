# -*- coding: utf-8 -*-
"""Build the ScreenPulse blog pages (tv/)."""
import html, os

OUT = os.path.dirname(os.path.abspath(__file__))

HEAD = u'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%23ffb648'/%3E%3Cpath d='M11 8l13 8-13 8z' fill='%231b1206'/%3E%3C/svg%3E">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css?v=2">
</head>
<body>
<header class="site">
  <div class="wrap">
    <a class="brand" href="index.html"><span class="mark">SP</span>Screen<span>Pulse</span></a>
    <input type="checkbox" id="nav" class="nav-toggle" aria-label="Open menu">
    <label for="nav" class="nav-btn" aria-hidden="true"><span></span></label>
    <nav class="site">
      <a href="hulu.html">Hulu</a>
      <a href="peacock.html">Peacock</a>
      <a href="hbo.html">HBO Max</a>
      <a href="netflix.html">Netflix</a>
      <a href="apple-tv.html">Apple TV+</a>
    </nav>
  </div>
</header>
'''

FOOT = u'''
<footer class="site">
  <div class="wrap">
    <div>
      <h4>ScreenPulse</h4>
      <p style="margin:0 0 10px;max-width:40ch">An independent guide to what is worth watching each month — and the quiet billing problems that can ruin a binge night.</p>
      <p style="margin:0;font-size:.86rem">Editorial picks are updated monthly. We are not affiliated with any streaming service.</p>
    </div>
    <div>
      <h4>Guides</h4>
      <ul>
        <li><a href="hulu.html">Hulu this month</a></li>
        <li><a href="peacock.html">Peacock this month</a></li>
        <li><a href="hbo.html">HBO Max this month</a></li>
        <li><a href="netflix.html">Netflix this month</a></li>
        <li><a href="apple-tv.html">Apple TV+ this month</a></li>
      </ul>
    </div>
    <div>
      <h4>Company</h4>
      <ul>
        <li><a href="index.html#about">About</a></li>
        <li><a href="index.html#contact">Contact</a></li>
        <li><a href="privacy.html">Privacy Policy</a></li>
        <li><a href="terms.html">Terms of Use</a></li>
      </ul>
    </div>
    <div class="fine">
      <p>ScreenPulse Media &middot; 2210 W Flagler St, Miami, FL 33135 &middot; &copy; 2026 ScreenPulse. All rights reserved.</p>
    </div>
  </div>
</footer>
'''

POPUP_AUTO = u'''<script>window.LEAD_AUTO = true;</script>
<script src="popup-init.js?v=1"></script>
<script src="popup.js?v=3"></script>'''

def popup_force(variant):
    return (u'<script>window.LEAD_FORCE = "%s";</script>\n' % variant) + \
           u'<script src="popup-init.js?v=1"></script>\n<script src="popup.js?v=3"></script>'


def article_page(slug, title, desc, eyebrow, h1, sub, img, kicker, date, read, body_html, popup, related=''):
    return HEAD.format(title=html.escape(title), desc=html.escape(desc)) + u'''
<section class="hero hero-sm" style="--hero-img:url('img/%s')">
  <div class="wrap">
    <div class="eyebrow"><i></i>%s</div>
    <h1>%s</h1>
    <p>%s</p>
    <div class="meta"><span class="pill">Updated %s</span><span class="dot"></span><span>%s</span></div>
  </div>
</section>

<main class="wrap">
  <div class="article">
    <div class="bylinerow"><span class="av">SP</span><b>ScreenPulse editors</b><span class="sep"></span><span>Updated monthly</span><span class="sep"></span><span>No spoilers</span></div>
    %s
    %s
    %s
    <p class="backlink"><a href="index.html">&larr; Back to all guides</a></p>
  </div>
</main>
''' % (img, eyebrow, h1, sub, date, read, body_html, related, "") + FOOT + u'''
%s
</body>
</html>
''' % popup


def pick(n, title, tag, text):
    return u'''<div class="pick"><div class="num">%s</div><div><span class="tag">%s</span><h3>%s</h3><p>%s</p></div></div>''' % (n, tag, title, text)


def toc(items):
    lis = u''.join(u'<li><a href="#%s">%s</a></li>' % (i, t) for i, t in items)
    return u'<div class="toc"><h4>In this guide</h4><ul>%s</ul></div>' % lis


def faq(items):
    out = u'<div class="faq">'
    for q, a in items:
        out += u'<details><summary>%s</summary><p>%s</p></details>' % (q, a)
    return out + u'</div>'


# ------------------------------------------------------------------ HULU
hulu_body = toc([('shows', 'Top 5 shows right now'), ('movies', 'Movies worth the night'), ('why', 'Why these are trending'), ('watch', 'How to watch'), ('faq', 'Questions readers ask')]) + u'''
<p>Hulu has quietly become the most balanced streaming service in the US: a deep film library, next-day network television, and a handful of FX originals that are better than most cinema releases. This month our editors kept coming back to the same five titles — not because they are new, but because viewers keep finishing them and starting them again.</p>
<p>Below is the short version, in the order we would actually recommend them for a normal Tuesday night.</p>

<h2 id="shows">Top 5 shows right now</h2>
''' + pick(1, 'The Bear', 'Hulu original &middot; comedy-drama', 'A fine-dining kitchen in Chicago where every episode feels like a held breath. The third season splits its time between the restaurant&rsquo;s opening night and the family grief that built it, and it is still the best-written show on American television. Start from the first season; each episode is about 30 minutes.') + pick(2, 'Sh&#333;gun', 'FX on Hulu &middot; historical drama', 'A 17th-century Japan written with real political patience: the subtitle work, costumes, and one extraordinary performance from Hiroyuki Sanada. It swept its awards year for a reason. If you only watch one episode, watch the fourth.') + pick(3, 'Only Murders in the Building', 'Hulu original &middot; comedy mystery', 'Three neighbours in the Arconia make a podcast about a murder in their own building. The fourth season keeps the jokes fast and the guest list absurd, and it is the easiest show on this list to watch with someone who does not normally like television drama.') + pick(4, 'The Handmaid&rsquo;s Tale', 'Hulu original &middot; dystopian drama', 'The final run is bleaker and tighter than the middle seasons. If you fell off around season three, the sixth season is the one that will pull you back — and it ends the way the book&rsquo;s readers always argued about.') + pick(5, 'Fargo', 'FX on Hulu &middot; crime anthology', 'Every season tells a different Midwest crime story, and the most recent one returns to the cold, funny, unsettling tone of the first. Anthology means you can jump straight to it.') + u'''
<h2 id="movies">Movies worth the night</h2>
<p>Hulu&rsquo;s film shelf rotates fast, so start with these before they disappear:</p>
<ul>
  <li><strong>Poor Things</strong> &mdash; a wild, visually ornate comedy about a woman learning the world from scratch. Strange, warm, and nothing else looks like it.</li>
  <li><strong>The Holdovers</strong> &mdash; a boarding-school Christmas story with three lonely people in an empty building. The best &ldquo;watch it in December&rdquo; film on the service.</li>
  <li><strong>Alien: Romulus</strong> &mdash; a small, nasty, practical-effects horror film that remembers why the original series worked.</li>
  <li><strong>Anatomy of a Fall</strong> &mdash; a courtroom drama about a marriage, in English and French, with no clear answer at the end. Watch it without your phone.</li>
</ul>

<h2 id="why">Why these are trending</h2>
<p>Two things push Hulu numbers every December: award-season rewatching, and the fact that Hulu is the only place where next-day network television lives alongside a prestige FX slate. The Bear and Sh&#333;gun both pick up new readers in November and December when critics&rsquo; lists come out, and The Holdovers has become a genuine holiday routine for readers who discover it two years late.</p>
<blockquote><p><strong>Editor&rsquo;s note:</strong> if you only have one hour tonight, watch the fourth episode of Sh&#333;gun or the first episode of The Bear. Both are self-contained enough to tell you instantly whether you want the rest.</p></blockquote>

<h2 id="watch">How to watch</h2>
<p>Hulu is available on iPhone and iPad, Android phones, Roku, Fire TV, Apple TV, Xbox and PlayStation, and every recent smart TV. Most newer Hulu plans bundle Disney+ and, on some tiers, ESPN+; older subscribers may still be on a legacy plan with different pricing. If you are a subscriber and the app suddenly asks you for a payment method again, or shows a renewal charge you did not expect, that is usually a billing issue rather than a playback one &mdash; check the subscription page before you cancel anything.</p>
<div class="note"><p><strong>Good to know:</strong> Hulu&rsquo;s film rights change on the first of every month. A title you saw in a trailer last week may already be gone, and something you dismissed last year can reappear without notice.</p></div>

<h2 id="faq">Questions readers ask</h2>
''' + faq([
    ('Is Hulu worth it in 2026?', 'If you watch network television or FX shows, yes — no other service carries both next-day broadcast and a full film library at the same price. If you only watch two or three big HBO-style dramas a year, a month-by-month subscription is cheaper.'),
    ('Why does a movie say &ldquo;expires in 3 days&rdquo;?', 'Hulu licenses films for fixed windows. When the window closes the title disappears completely, and it may return on a different service months later.'),
    ('I was charged after I cancelled — why?', 'Cancellations take effect at the end of the current paid period, and a renewal can cross that date if you cancelled on the last day. Refunds are handled by Hulu support, not your bank, in most cases.'),
]) + u'''
<!-- page popup: Hulu article -> Hulu popup -->
'''

# ------------------------------------------------------------------ PEACOCK
peacock_body = toc([('shows', 'Top 5 shows right now'), ('movies', 'Movies worth the night'), ('why', 'Why these are trending'), ('watch', 'How to watch'), ('faq', 'Questions readers ask')]) + u'''
<p>Peacock has a simple deal: it is the cheapest way to get a huge film library, live sports, and a small number of genuinely strange original shows that no other service would make. The catalogue is uneven, but the highs are very high — and a few of them are among the most-watched titles of the month.</p>

<h2 id="shows">Top 5 shows right now</h2>
''' + pick(1, 'The Traitors', 'Peacock original &middot; reality competition', 'A castle, a cast of familiar reality faces, and one round-table vote every night. It is the most-talked-about show in the office right now because it needs no backstory — start anywhere and you are hooked by the second banishment.') + pick(2, 'Poker Face', 'Peacock original &middot; mystery', 'Natasha Lyonne hitchhikes across America and solves a murder in every town. A new case each week, old-fashioned toy-box structure, and far more heart than the premise suggests. Perfect for people who miss detective shows with a closed ending each episode.') + pick(3, 'Ted', 'Peacock original &middot; comedy', 'A foul-mouthed stuffed bear moves back in with the boy who loved him. It is a lot smarter than a prequel to a comedy-film franchise needs to be, and the 1990s Massachusetts setting is done with real affection.') + pick(4, 'The Office', 'Library &middot; comedy', 'Always on this list. Peacock has the whole US run and the extended superfan cuts, which add back deleted scenes that turn a rewatch into something closer to a radio play.') + pick(5, 'Love Island USA', 'Peacock original &middot; reality', 'The summer&rsquo;s water-cooler show keeps getting watched through winter. If you have never watched one, start with the most recent season and you will understand every reference your friends make for the next year.') + u'''
<h2 id="movies">Movies worth the night</h2>
<ul>
  <li><strong>The Wild Robot</strong> &mdash; an animated film about a robot raising a gosling on a deserted island. Quiet, beautiful, and somehow the best family movie in years.</li>
  <li><strong>Oppenheimer</strong> &mdash; three hours of people in rooms arguing about consequences, and it moves like a thriller. Watch it in two sittings if the runtime worries you.</li>
  <li><strong>Wicked</strong> &mdash; the Broadway adaptation with a big, sincere heart and a soundtrack that will follow you to work the next morning.</li>
  <li><strong>Dr. Seuss&rsquo; How the Grinch Stole Christmas</strong> &mdash; the live-action one, in season, and still the most rewatched holiday title on the service every December.</li>
</ul>

<h2 id="why">Why these are trending</h2>
<p>Peacock&rsquo;s traffic this month is driven by two very different audiences: people looking for live sports and background comfort television (The Office), and people who want one unmissable reality or mystery series. The Traitors does the heavy lifting there — each week&rsquo;s episode produces a fresh wave of new viewers who then go through the back catalogue in order. Meanwhile the film library carries the December viewers: The Wild Robot and Wicked are exactly what a family looks for after dinner.</p>
<blockquote><p><strong>Editor&rsquo;s note:</strong> if the only reason you are opening Peacock is one show, subscribe for the length of that show and cancel. It is $7.99 a month with ads on the standard plan; paying for a whole year on a show you finish in three weeks is how people end up with charges they forget about.</p></blockquote>

<h2 id="watch">How to watch</h2>
<p>Peacock runs on iPhone, iPad, Android, Roku, Fire TV, Apple TV, Xbox, PlayStation and most smart TVs. The app is free to install; a subscription unlocks the library, and some sporting events are on the free tier. If the app asks you to update your payment method or shows an annual renewal you do not recognise, deal with it from the account page before you re-enter card details — a failed payment can leave your plan active for about a day and then lock playback.</p>
<div class="note"><p><strong>Good to know:</strong> Peacock&rsquo;s plans and prices changed several times in the last two years. If you are on a plan that no longer exists, it keeps working at the price you signed up for until you change it — so it is worth checking what you actually pay.</p></div>

<h2 id="faq">Questions readers ask</h2>
''' + faq([
    ('Is Peacock free?', 'There is a free tier with a limited selection and live sports, but most of the shows above need a paid plan.'),
    ('Why does an episode stop after a while?', 'On ad-supported plans playback can stall if the ad server has a hiccup. Restarting the app or switching from Wi-Fi to mobile data usually fixes it.'),
    ('Can I cancel after a season ends?', 'Yes — plans are monthly and cancel at the end of the current period. You keep access until the period ends even after cancelling.'),
]) + u'''
'''

# ------------------------------------------------------------------ HBO MAX
hbo_body = toc([('shows', 'Top 5 shows right now'), ('movies', 'Movies worth the night'), ('why', 'Why these are trending'), ('watch', 'How to watch'), ('faq', 'Questions readers ask')]) + u'''
<p>HBO Max is the only service whose library regularly makes the case for paying full price: prestige drama, a film catalogue that goes back fifty years, and a docu mini-series every month. This month the top of the chart is predictable in the best way — original series people are still catching up on, and a handful of films that get rewatching every winter.</p>

<h2 id="shows">Top 5 shows right now</h2>
''' + pick(1, 'The Last of Us', 'HBO original &middot; drama', 'A post-apocalyptic road story that is really about a father and a daughter who are not related. The second season is shorter, harsher, and has one episode that everyone talks about the next morning. Start with season one.') + pick(2, 'House of the Dragon', 'HBO original &middot; fantasy', 'Targaryen family history told as a slow-motion civil war. No dragons-as-main-character nonsense — this is a political drama where every conversation has a knife under it.') + pick(3, 'The White Lotus', 'HBO original &middot; satirical drama', 'A different luxury resort every season, and a group of guests whose money does not protect them from themselves. Each season works on its own. Pick the one set where you would most like to be on holiday.') + pick(4, 'The Penguin', 'HBO original &middot; crime', 'A mob story set in Gotham after the last Batman film, with Colin Farrell under a remarkable amount of makeup. Eight episodes, no need for a superhero refresher.') + pick(5, 'Succession', 'HBO original &middot; drama', 'Finished, still the most rewatched show on the service. Four seasons of a family fighting over a company, and the best comedy-of-manners writing of its decade.') + u'''
<h2 id="movies">Movies worth the night</h2>
<ul>
  <li><strong>Dune: Part Two</strong> &mdash; a science-fiction epic that earns its scale. Watch Part One first, or read nothing and enjoy being lost for two and a half hours.</li>
  <li><strong>The Batman</strong> &mdash; three hours of rain, detective work and a score that does most of the talking. The most complete superhero film of its era.</li>
  <li><strong>The Godfather</strong> &mdash; yes, it is on here, restored. Watching it once a year is not a clich&eacute; for nothing.</li>
  <li><strong>Mad Max: Fury Road</strong> &mdash; the loudest, cleanest action film ever made. Two hours, no dialogue for the first twenty minutes.</li>
</ul>

<h2 id="why">Why these are trending</h2>
<p>HBO&rsquo;s December is annual-awards-catch-up season. The Last of Us and House of the Dragon draw new viewers who wait for the full season, and The Penguin finished its run to enough word of mouth that it is now the most-started limited series on the service. Meanwhile, the film catalogue gets a winter bump: Dune and The Batman are the two movies readers most often say they are watching &ldquo;again, properly this time&rdquo;.</p>
<blockquote><p><strong>Editor&rsquo;s note:</strong> HBO Max subscription plans are the most expensive of the major US services after the latest price change. If you are between shows, the cheapest way to use it is month-by-month — subscribe when something you want finishes, cancel when you finish it.</p></blockquote>

<h2 id="watch">How to watch</h2>
<p>HBO Max works on iPhone, iPad, Android, Roku, Fire TV, Apple TV, Xbox and smart TVs; some older devices are now on the &ldquo;legacy&rdquo; app and get updates later. Playback issues on a TV are usually a sign-in problem after a password change — signing out and back in once fixes most of them. If a renewal looks wrong, check the plan page: annual plans renew a full year at once, which surprises people who signed up and forgot.</p>
<div class="note"><p><strong>Good to know:</strong> HBO Max&rsquo;s name and pricing have changed more than once. Your plan name in the app may not match the price on your card statement — check billing history before you dispute a charge.</p></div>

<h2 id="faq">Questions readers ask</h2>
''' + faq([
    ('Do I need to watch the movies before the shows?', 'No. The Penguin stands alone, and The Last of Us is adapted from a game but explains everything you need.'),
    ('Is HBO Max the same as Max?', 'It is the same service — the branding went from HBO Max to Max and back to HBO Max. Your account and watchlist did not change.'),
    ('Why did my annual plan charge look bigger this year?', 'Annual plans renew once and include any price increase that took effect during the year. The app shows the new price on the plan page.'),
]) + u'''
'''

# ------------------------------------------------------------------ NETFLIX
netflix_body = toc([('shows', 'Top 5 shows right now'), ('movies', 'Movies worth the night'), ('why', 'Why these are trending'), ('watch', 'How to watch'), ('faq', 'Questions readers ask')]) + u'''
<p>Netflix is less a library than a weather system: a few titles dominate the world for a week, then disappear from conversation entirely. This month the top of the chart is a mix of returning giants and one small, brilliant limited series that people finished in a single night.</p>

<h2 id="shows">Top 5 shows right now</h2>
''' + pick(1, 'Stranger Things', 'Netflix original &middot; science-fiction', 'The final season lands the way the series always wanted to end — big set pieces, a group of kids who grew up in real time, and a long goodbye. Watch from the beginning again if you have not since season one.') + pick(2, 'Wednesday', 'Netflix original &middot; comedy mystery', 'The Addams daughter at a boarding school full of monsters, with a great dance every few episodes. The second season deepens the family politics and keeps the deadpan tone exactly where it was.') + pick(3, 'Squid Game', 'Netflix original &middot; survival drama', 'The Korean series whose third and final round wraps the story. If you watched only the first, go back to the second — the second half of the story is more about the players than the games.') + pick(4, 'The Night Agent', 'Netflix original &middot; political thriller', 'A phone in a basement rings and a low-level FBI agent gets pulled into a conspiracy. It is airport-paperback television, and there is nothing wrong with that.') + pick(5, 'Adolescence', 'Netflix limited series &middot; drama', 'Four episodes, each shot in one continuous take, about a family after a schoolboy is arrested. Short, devastating, and the most-taught series of the year.') + u'''
<h2 id="movies">Movies worth the night</h2>
<ul>
  <li><strong>KPop Demon Hunters</strong> &mdash; animated, funny, and impossible to get out of your head. The year&rsquo;s runaway crossover.</li>
  <li><strong>Black Mirror: Bandersnatch</strong> &mdash; the choose-your-own-adventure film. Better with a friend and snacks.</li>
  <li><strong>The Wonderful Story of Henry Sugar</strong> &mdash; forty minutes of Roald Dahl, Wes Anderson style. An easy entry when you have not got time for a feature.</li>
  <li><strong>Glass Onion</strong> &mdash; a puzzle-box whodunit. Watch it for the joy of the structure even if you guess the killer.</li>
</ul>

<h2 id="why">Why these are trending</h2>
<p>Netflix&rsquo;s numbers are driven by the two titles you cannot escape on any feed — Stranger Things&rsquo; finale and Wednesday&rsquo;s second season &mdash; and by the steady word-of-mouth of Adolescence, which is being recommended by teachers as often as by viewers. What links them is that they are all finishable: six to nine episodes, a closed story, and enough conversation around them to feel like a shared event.</p>
<blockquote><p><strong>Editor&rsquo;s note:</strong> if you have 45 minutes and no patience, watch one episode of Adolescence. It is the best thing on the service this month and it asks for less of your evening than anything else here.</p></blockquote>

<h2 id="watch">How to watch</h2>
<p>Netflix has a free ad-supported plan in most markets, and paid plans adjust upward in price periodically. It runs everywhere — phones, tablets, smart TVs, consoles, browsers. One thing to look out for on family accounts: a plan&rsquo;s household limit can block a signed-in device when someone travels, which sometimes looks like a payment error but is really a location check.</p>
<div class="note"><p><strong>Good to know:</strong> Netflix rotates around 40&ndash;60 titles a month, but its own originals stay. If a film keeps appearing and disappearing, it is licensed; if it is always there, it is a Netflix original.</p></div>

<h2 id="faq">Questions readers ask</h2>
''' + faq([
    ('Is the cheapest Netflix plan ad-free?', 'No — the entry plan shows ads. If ads bother you, the ad-free tiers cost one or two steps more per month.'),
    ('Can I watch Stranger Things in 4K?', 'Only on the higher plan tiers and on a 4K-capable TV or phone.'),
    ('Why does a title show as unavailable?', 'Licensing, region, or your account&rsquo;s household setting. Signing out and in again fixes the household case.'),
]) + u'''
'''

# ------------------------------------------------------------------ APPLE TV+
apple_body = toc([('shows', 'Top 5 shows right now'), ('movies', 'Movies worth the night'), ('why', 'Why these are trending'), ('watch', 'How to watch'), ('faq', 'Questions readers ask')]) + u'''
<p>Apple TV+ has the smallest shelf of any major service and the highest hit rate. Almost everything on it is an original, made with a film-level budget, which means the monthly list is short and the recommendations are almost entirely about taste. If you are here because you just got an Apple device and a free trial, this is what is actually worth your evening.</p>

<h2 id="shows">Top 5 shows right now</h2>
''' + pick(1, 'Severance', 'Apple original &middot; thriller', 'Office workers whose memories are surgically split between work and home. The first season is a puzzle; the second is a knife. The best piece of original television Apple has made.') + pick(2, 'Slow Horses', 'Apple original &middot; spy drama', 'Gary Oldman as the worst spy in London, with a team of MI5 rejects who keep solving the cases the real officers miss. Six episodes a season, excellently written, criminally under-watched.') + pick(3, 'Ted Lasso', 'Apple original &middot; comedy', 'An American football coach takes over an English football club. Warm without being sticky, and the third season ends it properly.') + pick(4, 'Shrinking', 'Apple original &middot; comedy-drama', 'A therapist starts saying exactly what he thinks to his patients. Funny, sad in the right places, and built around three very good performances.') + pick(5, 'Silo', 'Apple original &middot; science-fiction', 'Ten thousand people living in a buried tower, told that the outside is poisonous. The mystery deepens in a controlled way that keeps you watching.') + u'''
<h2 id="movies">Movies worth the night</h2>
<ul>
  <li><strong>CODA</strong> &mdash; the heartfelt family film that won Best Picture; a quiet Sunday watch.</li>
  <li><strong>Killers of the Flower Moon</strong> &mdash; three and a half hours of American history told with real anger. Split it over two nights.</li>
  <li><strong>Fly Me to the Moon</strong> &mdash; a lightly comic, old-fashioned romance about staging the moon landing.</li>
  <li><strong>Wolfwalkers</strong> &mdash; hand-drawn animation that looks like nothing else on the service.</li>
</ul>

<h2 id="why">Why these are trending</h2>
<p>Apple&rsquo;s traffic spikes whenever a new iPhone or Mac is set up &mdash; and most of those readers land on the trial page and ask what to open first. Severance and Slow Horses remain the two most-recommended titles; Shrinking has been gaining on them thanks to word of mouth. The film side is smaller but reliable, especially for viewers who want something to watch with family.</p>
<blockquote><p><strong>Editor&rsquo;s note:</strong> if you are on a free trial and only have a week, watch Severance&rsquo;s first two episodes and one season of Slow Horses. That is the service at its absolute best.</p></blockquote>

<h2 id="watch">How to watch</h2>
<p>The Apple TV app is pre-installed on iPhone, iPad, Mac and Apple TV, and downloadable on Android, Roku, Fire TV and modern smart TVs. Subscriptions are usually billed through your Apple Account, which also means the charge shows up alongside apps and iCloud storage &mdash; a common reason a renewal looks unfamiliar on a card statement.</p>
<div class="note"><p><strong>Good to know:</strong> if a renewal charge appears on your card and you do not remember subscribing, check the subscriptions list in your device settings before calling anyone. There is a good chance it is an old trial that converted.</p></div>

<h2 id="faq">Questions readers ask</h2>
''' + faq([
    ('Do I need an iPhone to use Apple TV+?', 'No. The app runs on Android, Roku, Fire TV, smart TVs and the web — though the free trial comes tied to a new device purchase.'),
    ('Is Apple TV+ the same as the Apple TV app?', 'The app is the player; TV+ is the subscription inside it. The app can also show other services you have, like Starz.'),
    ('Why was I charged by Apple, not by Apple TV+?', 'Billing goes through your Apple Account (the same one used for iCloud and the App Store), so the line on a statement says Apple.'),
]) + u'''
'''

pages = [
    ('hulu.html',
     'Top Performing Movies & Shows on Hulu This Month (December 2026) — ScreenPulse',
     'What to watch on Hulu this month: top-performing shows and movies, why they are trending, and how to stream them on any device.',
     'Hulu &middot; December guide',
     'Top Performing Movies &amp; Shows on Hulu This Month',
     'Five shows and four films our readers are actually finishing this month &mdash; plus the billing quirk that catches Hulu subscribers out.',
     'hulu.jpg', u'<span class="pill">Hulu</span>', 'December 2026', '8 min read', hulu_body, popup_force('hulu-charge')),
    ('peacock.html',
     'Top Performing Movies & Shows on Peacock This Month (December 2026) — ScreenPulse',
     'What to watch on Peacock this month: the top shows and movies, why they are trending, and how to stream on any device.',
     'Peacock &middot; December guide',
     'Top Performing Movies &amp; Shows on Peacock This Month',
     'The Traitors, The Wild Robot, and the comfort show nobody can stop rewatching &mdash; our Peacock picks for December.',
     'peacock.jpg', u'<span class="pill">Peacock</span>', 'December 2026', '8 min read', peacock_body, popup_force('peacock-charge')),
    ('hbo.html',
     'Top Performing Movies & Shows on HBO Max This Month (December 2026) — ScreenPulse',
     'What to watch on HBO Max this month: the top series and films, why they are trending, and how to watch on any device.',
     'HBO Max &middot; December guide',
     'Top Performing Movies &amp; Shows on HBO Max This Month',
     'Prestige drama, a mob story with a great coat, and the films people are rewatching properly this winter.',
     'hbo.jpg', u'<span class="pill">HBO Max</span>', 'December 2026', '8 min read', hbo_body, popup_force('hbo-charge')),
    ('netflix.html',
     'Top Performing Movies & Shows on Netflix This Month (December 2026) — ScreenPulse',
     'What is big on Netflix this month: the top-performing series and films, why they are trending, and how to watch on any device.',
     'Netflix &middot; December guide',
     'Top Performing Movies &amp; Shows on Netflix This Month',
     'A finale years in the making, a one-take drama that everyone is recommending, and the films worth your evening this month.',
     'netflix.jpg', u'<span class="pill">Netflix</span>', 'December 2026', '8 min read', netflix_body, POPUP_AUTO),
    ('apple-tv.html',
     'Top Performing Shows & Movies on Apple TV+ This Month (December 2026) — ScreenPulse',
     'What to watch on Apple TV+ this month: the top shows and films, why they are trending, and how to watch on any device.',
     'Apple TV+ &middot; December guide',
     'Top Performing Shows &amp; Movies on Apple TV+ This Month',
     'Small catalogue, high hit rate: the five shows and four films worth your free trial &mdash; and what to do if a renewal charge looks unfamiliar.',
     'appletv.jpg', u'<span class="pill">Apple TV+</span>', 'December 2026', '7 min read', apple_body, popup_force('apple')),
]

INK = {
  'hulu.html':    '#1ce783',
  'peacock.html': '#ffb648',
  'hbo.html':     '#7b6cff',
  'netflix.html': '#ff4a4a',
  'apple-tv.html': '#e8ecf7',
}
FIGS = {
  'hulu.html': ('in-hulu.jpg', 'A cinema screening &mdash; the kind of night the streaming services are competing with.'),
  'peacock.html': ('in-peacock.jpg', 'An outdoor movie night: blankets, string lights, and a screen.'),
  'hbo.html': ('in-hbo.jpg', 'A vintage projector in a dim room &mdash; the look HBO still sells.'),
  'netflix.html': ('in-netflix.jpg', 'Family movie night in the living room.'),
  'apple-tv.html': ('in-appletv.jpg', 'A quiet evening in front of the television.'),
}

def card_for(slug, title, desc, img, badge):
    color = INK.get(slug, '#ffb648')
    return u'''<a class="card" href="%s" style="--pc:%s">
      <div class="thumb"><img src="img/%s" alt="%s" loading="lazy"><span class="badge"><i></i>%s</span></div>
      <div class="body"><h3>%s</h3><p>%s</p><span class="more">Read the guide</span></div>
    </a>''' % (slug, color, img, html.escape(badge), badge, title, desc)

META = {slug: (title, desc, img, kicker) for slug, title, desc, eyebrow, h1, sub, img, kicker, date, read, body, popup in pages}

for slug, title, desc, eyebrow, h1, sub, img, kicker, date, read, body, popup in pages:
    # lede paragraph right after the table of contents
    body = body.replace('</div>\n<p>', '</div>\n<p class="lede">', 1)
    # inline figure before the "why trending" section
    fig = FIGS[slug]
    body = body.replace('<h2 id="why">', '<figure><img src="img/%s" alt="" loading="lazy"><figcaption>%s</figcaption></figure>\n<h2 id="why">' % fig, 1)
    # related guides (other platforms)
    others = [x for x in INK.keys() if x != slug][:3]
    rel = u'<div class="related"><h2>More guides this month</h2><div class="cards">'
    for o in others:
        t, d, im, b = META[o]
        rel += card_for(o, t.split(' &mdash; ')[0] if ' &mdash; ' in t else t, d, im, b)
    rel += u'</div></div>'
    out = article_page(slug, title, desc, eyebrow, h1, sub, img, kicker, date, read, body, popup, rel)
    with open(os.path.join(OUT, slug), 'w', encoding='utf-8', newline='\n') as f:
        f.write(out)
    print('wrote', slug, len(out))


# ------------------------------------------------------------------ INDEX
idx_body = u"""
<section class="section" id="pick">
  <div class="section-head">
    <div><div class="section-label">Editor&rsquo;s pick</div><h2>Open this one first</h2></div>
    <p class="lead" style="max-width:34ch;margin:0">The guide we would send a friend tonight &mdash; biggest shows, widest film shelf, least small print.</p>
  </div>
  <a class="spot" href="peacock.html">
    <div class="pic"><img src="img/peacock.jpg" alt="Peacock guide" loading="lazy"><span class="tag">Peacock &middot; December</span></div>
    <div class="txt">
      <div class="k">Editor&rsquo;s pick</div>
      <h3>Top Performing Movies &amp; Shows on Peacock</h3>
      <p>The Traitors, The Wild Robot, and the comfort show nobody can stop rewatching &mdash; plus why a renewal can look different from the plan price.</p>
      <span class="go">Read the guide &rarr;</span>
    </div>
  </a>
</section>

<section class="section" id="guides">
  <div class="section-head">
    <div><div class="section-label">What to watch</div><h2>This month&rsquo;s guides</h2></div>
    <p class="lead" style="max-width:36ch;margin:0">One short guide per service, refreshed every month. No spoilers in the first paragraph.</p>
  </div>
  <div class="cards">
    <a class="card" href="peacock.html" style="--pc:#ffb648">
      <div class="thumb"><img src="img/peacock.jpg" alt="Peacock guide" loading="lazy"><span class="badge"><i></i>Peacock</span></div>
      <div class="body"><h3>Top Performing Movies &amp; Shows on Peacock</h3><p>The Traitors, The Wild Robot, and the one show everyone is talking about in the group chat.</p><span class="more">Read the guide</span></div>
    </a>
    <a class="card" href="hulu.html" style="--pc:#1ce783">
      <div class="thumb"><img src="img/hulu.jpg" alt="Hulu guide" loading="lazy"><span class="badge"><i></i>Hulu</span></div>
      <div class="body"><h3>Top Performing Movies &amp; Shows on Hulu</h3><p>The Bear, Sh&#333;gun and a film shelf that rotates faster than you think.</p><span class="more">Read the guide</span></div>
    </a>
    <a class="card" href="hbo.html" style="--pc:#7b6cff">
      <div class="thumb"><img src="img/hbo.jpg" alt="HBO Max guide" loading="lazy"><span class="badge"><i></i>HBO Max</span></div>
      <div class="body"><h3>Top Performing Movies &amp; Shows on HBO Max</h3><p>The Last of Us, The Penguin, and the films worth rewatching properly.</p><span class="more">Read the guide</span></div>
    </a>
    <a class="card" href="netflix.html" style="--pc:#ff4a4a">
      <div class="thumb"><img src="img/netflix.jpg" alt="Netflix guide" loading="lazy"><span class="badge"><i></i>Netflix</span></div>
      <div class="body"><h3>Top Performing Movies &amp; Shows on Netflix</h3><p>The finale everyone is discussing, and the four-episode drama to start tonight.</p><span class="more">Read the guide</span></div>
    </a>
    <a class="card" href="apple-tv.html" style="--pc:#e8ecf7">
      <div class="thumb"><img src="img/appletv.jpg" alt="Apple TV+ guide" loading="lazy"><span class="badge"><i></i>Apple TV+</span></div>
      <div class="body"><h3>Top Performing Shows &amp; Movies on Apple TV+</h3><p>Severance, Slow Horses and the highest hit-rate shelf in streaming.</p><span class="more">Read the guide</span></div>
    </a>
  </div>
</section>

<section class="section" id="how">
  <div class="section-head">
    <div><div class="section-label">How we work</div><h2>Small guides, written by people who watch the stuff</h2></div>
  </div>
  <div class="feat">
    <div class="fitem">
      <div class="ic"><svg viewBox="0 0 24 24"><path d="M4 5h16v14H4z"/><path d="M8 9h8M8 13h5"/></svg></div>
      <h3>Checked every month</h3>
      <p>Each list is rewritten against what the service is actually carrying this month &mdash; not copied from a press release.</p>
    </div>
    <div class="fitem">
      <div class="ic"><svg viewBox="0 0 24 24"><path d="M12 3l2.6 5.4 5.9.8-4.3 4.2 1 5.8L12 16.5 6.8 19.2l1-5.8L3.5 9.2l5.9-.8z"/></svg></div>
      <h3>Five picks, not fifty</h3>
      <p>A short list you can finish deciding over. If a title is not worth the evening, it does not make the page.</p>
    </div>
    <div class="fitem">
      <div class="ic"><svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="12" rx="2"/><path d="M8 21h8M12 17v4"/></svg></div>
      <h3>Written for your device</h3>
      <p>Every guide explains how the service behaves on phones, smart TVs and sticks &mdash; including the billing small print.</p>
    </div>
  </div>
</section>

<section class="section" id="about">
  <div class="band">
    <div class="pic"><img src="img/editorial.jpg" alt="Watching a film at the cinema" loading="lazy"></div>
    <div class="txt">
      <div class="section-label">About ScreenPulse</div>
      <h2>We are not affiliated with any streaming service.</h2>
      <p>We do not publish a hundred posts a day. Each guide is a short list of titles worth your evening, checked against the service&rsquo;s current catalogue and rewritten each month. No fake trailers, no invented ratings.</p>
      <p id="contact">Spot a mistake or a title that has left the service? <a href="mailto:hello@heartlines.live">hello@heartlines.live</a> &mdash; we fix it in the next monthly pass.</p>
      <div class="sign">The ScreenPulse editors</div>
    </div>
  </div>
</section>

<section class="section">
  <div class="section-head">
    <div><div class="section-label">Questions</div><h2>Good to know</h2></div>
  </div>
  <div class="faq">
    <details><summary>Why only five services?</summary><p>Because those five cover most of what people in the US actually scroll past every night. We would rather do five guides properly than twenty badly.</p></details>
    <details><summary>Are the picks paid placements?</summary><p>No. Services do not pay to appear, and we do not take affiliate fees on the titles. The site is supported by advertising.</p></details>
    <details><summary>Why does my bill sometimes look different from the plan price?</summary><p>Annual plans, price increases and trial conversions can all change the amount on a statement without changing what the app shows. The monthly guide for each service explains the common cases.</p></details>
  </div>
</section>

<section class="section">
  <div class="news">
    <div><h3>The monthly watchlist, once a month</h3><p>Five services, five picks, one email. No spam &mdash; unsubscribe in a click.</p></div>
    <form onsubmit="return false;"><input type="email" placeholder="you@example.com" aria-label="Email address"><button type="submit">Subscribe</button></form>
  </div>
</section>
"""

idx = HEAD.format(title='ScreenPulse — What to Watch on Peacock, Hulu, HBO Max, Netflix &amp; Apple TV+',
                  desc='Monthly streaming guides: the top-performing movies and shows on Peacock, Hulu, HBO Max, Netflix and Apple TV+, and how to watch them on any device.') + u"""
<section class="hero" style="--hero-img:url('img/hero-night.jpg')">
  <div class="wrap">
    <div class="eyebrow"><i></i>Monthly streaming guide &middot; December 2026</div>
    <h1>What to watch tonight, <em>without the ten-minute scroll.</em></h1>
    <p>Five services. Five short, honest lists. Updated every month &mdash; and written for the device you already own.</p>
    <div class="hero-actions">
      <a class="btn" href="#guides">See this month&rsquo;s guides</a>
      <a class="btn-ghost" href="#how">How we pick</a>
    </div>
    <div class="hero-stats">
      <div><strong>5</strong><span>Services covered</span></div>
      <div><strong>25</strong><span>Picks this month</span></div>
      <div><strong>Dec</strong><span>Freshly updated</span></div>
    </div>
  </div>
</section>

<div class="strip">
  <div class="wrap">
    <span class="lbl">Jump to</span>
    <a class="plink" href="peacock.html"><i style="background:#111;border:1px solid rgba(255,255,255,.28)">P</i>Peacock</a>
    <a class="plink" href="hulu.html"><i style="background:#1ce783;color:#04120a">h</i>Hulu</a>
    <a class="plink" href="hbo.html"><i style="background:#0026ff">M</i>HBO Max</a>
    <a class="plink" href="netflix.html"><i style="background:#e50914">N</i>Netflix</a>
    <a class="plink" href="apple-tv.html"><i style="background:#f5f5f7;color:#111">A</i>Apple TV+</a>
  </div>
</div>

<main class="wrap">
""" + idx_body + u"""
</main>
""" + FOOT + u"""
%s
</body>
</html>
""" % POPUP_AUTO

with open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8', newline='\n') as f:
    f.write(idx)
print('wrote index.html', len(idx))
