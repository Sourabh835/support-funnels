import json, urllib.request, urllib.parse, os

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36'}
def api(q):
    u = ("https://commons.wikimedia.org/w/api.php?action=query&format=json&list=search"
         "&srnamespace=6&srlimit=8&srsearch=" + urllib.parse.quote(q))
    r = urllib.request.Request(u, headers=UA)
    d = json.load(urllib.request.urlopen(r, timeout=30))
    return [x['title'] for x in d['query']['search']]

for q in ["Peacock streaming logo svg", "HBO Max logo svg", "Peacock logo"]:
    print("##", q)
    for t in api(q): print("  ", t)
