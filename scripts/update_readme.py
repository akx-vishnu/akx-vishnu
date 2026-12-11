import json, os, re, urllib.request

USER = "akx-vishnu"

def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={
        "Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-readme",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def clean(s):
    return re.sub(r"[\[\]<>|\r\n]", " ", s or "").strip()

repos = api(f"/users/{USER}/repos?sort=created&per_page=50")
projects = [r for r in repos if not r["fork"] and r["homepage"] and r["name"] != USER][:5]
prs = api(f"/search/issues?q=author:{USER}+type:pr+is:merged+-user:{USER}&sort=updated&per_page=5")["items"]

lines = ["## 🆕 Latest projects", ""]
lines += [f"- [{r['name']}]({r['html_url']}) · [live]({r['homepage']}) {clean(r['description'])}" for r in projects]
lines += ["", "## 🔀 Recent merged pull requests", ""]
lines += [f"- [{p['repository_url'].split('/repos/')[1]}#{p['number']}]({p['html_url']}) {clean(p['title'])}" for p in prs]

with open("README.md", encoding="utf-8") as f:
    text = f.read()
block = "<!-- START -->\n" + "\n".join(lines) + "\n<!-- END -->"
new = re.sub(r"<!-- START -->.*?<!-- END -->", lambda _: block, text, flags=re.S)
with open("README.md", "w", encoding="utf-8", newline="\n") as f:
    f.write(new)
