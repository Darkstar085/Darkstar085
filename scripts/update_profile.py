import base64
from collections import Counter
import html
import json
import os
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
README = ROOT / "README.md"
LOGIN = "Darkstar085"
FONT = "'JetBrains Mono', 'Fira Code', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    name
    bio
    location
    websiteUrl
    avatarUrl
    followers { totalCount }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays { contributionCount date }
        }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
      totalCount
      nodes {
        name
        url
        homepageUrl
        description
        stargazerCount
        forkCount
        isArchived
        pushedAt
        primaryLanguage { name }
      }
    }
  }
}
"""


def fetch_json(url: str, token: str, payload: dict | None = None) -> dict:
    headers = {
        "Authorization": f"Bearer {token}",
        "User-Agent": "Darkstar085-Profile-Updater",
        "Content-Type": "application/json",
    }
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Darkstar085-Profile-Updater"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def wrap_two_lines(text: str, max_chars: int = 52) -> tuple[str, str]:
    clean = " ".join((text or "No description provided.").split())
    words = clean.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        nxt = f"{cur} {w}".strip()
        if len(nxt) <= max_chars:
            cur = nxt
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > 2:
        second = lines[1][: max_chars - 3].rstrip() + "..."
        return lines[0], second
    return (lines[0] if len(lines) > 0 else ""), (lines[1] if len(lines) > 1 else "")


def level_color(count: int) -> str:
    if count == 0:
        return "#142026"
    if count <= 2:
        return "#0e4429"
    if count <= 5:
        return "#006d32"
    if count <= 10:
        return "#26a641"
    return "#39d353"


def compute_stack(repos: list[dict]) -> str:
    skip = {"Makefile"}
    counts = Counter(
        (r.get("primaryLanguage") or {}).get("name")
        for r in repos
        if not r["isArchived"] and ((r.get("primaryLanguage") or {}).get("name") not in (None, *skip))
    )
    top = [lang for lang, _ in counts.most_common(5)]
    return " · ".join(top) if top else "Kotlin · Java · C++ · Python · Bash"


def compute_streak(weeks: list[dict]) -> int:
    days = [d["contributionCount"] for w in weeks for d in w["contributionDays"]]
    if not days:
        return 0
    if days[-1] == 0:
        days = days[:-1]
    streak = 0
    for count in reversed(days):
        if count > 0:
            streak += 1
        else:
            break
    return streak


def render_hero(user: dict, total_stars: int, public_repos: int, stack_str: str, avatar_b64: str) -> str:
    name = html.escape((user.get("name") or LOGIN).strip())
    login = html.escape(user.get("login") or LOGIN)
    bio = html.escape(" ".join((user.get("bio") or "").split()))
    location = html.escape((user.get("location") or "").strip())
    followers = user["followers"]["totalCount"]
    web_raw = (user.get("websiteUrl") or "darkstar085.github.io").strip()
    web_display = html.escape(re.sub(r"^https?://", "", web_raw).rstrip("/"))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="330" viewBox="0 0 880 330" fill="none">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="880" y2="330" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0b1014"/>
      <stop offset="100%" stop-color="#0e151a"/>
    </linearGradient>
    <pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="2" fill="#000000" fill-opacity="0.16"/>
    </pattern>
    <clipPath id="avatarClip">
      <rect x="74" y="84" width="128" height="128" rx="4"/>
    </clipPath>
    <style>
      .mono {{ font-family: {FONT}; }}
      .blink {{ animation: blink 1.1s steps(2, start) infinite; }}
      @keyframes blink {{ to {{ opacity: 0; }} }}
    </style>
  </defs>

  <rect x="1" y="1" width="878" height="328" rx="10" fill="url(#bgGrad)" stroke="#1e2d34" stroke-width="1.5"/>

  <path d="M1 11C1 5.477 5.477 1 11 1H869C874.523 1 879 5.477 879 11V34H1V11Z" fill="#121a20"/>
  <line x1="1" y1="34" x2="879" y2="34" stroke="#1e2d34" stroke-width="1"/>
  <rect x="16" y="10" width="18" height="14" rx="2.5" fill="#0c1216" stroke="#34d399" stroke-width="1"/>
  <path d="M20 14.5L23.5 17L20 19.5M25 19.5H29.5" stroke="#34d399" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
  <text x="42" y="21" fill="#52606d" font-size="11" class="mono">tmux 3.4</text>
  <text x="440" y="22" text-anchor="middle" fill="#7d8590" font-size="12" class="mono">darkstar@Yui: ~/profile · bash_it (zork)</text>
  <line x1="814" y1="21" x2="823" y2="21" stroke="#6b7a86" stroke-width="1.5" stroke-linecap="round"/>
  <rect x="835" y="13" width="9" height="9" rx="1" stroke="#6b7a86" stroke-width="1.5" fill="none"/>
  <path d="M856 13L865 22M865 13L856 22" stroke="#7d8590" stroke-width="1.5" stroke-linecap="round"/>

  <rect x="16" y="48" width="244" height="240" rx="6" fill="#0c1216" stroke="#1b2a30" stroke-width="1"/>
  <text x="28" y="66" fill="#34d399" font-size="11" class="mono">[pane 0: identity]</text>

  <rect x="70" y="80" width="136" height="136" rx="6" fill="#090e11" stroke="#34d399" stroke-width="1.5"/>
  <image href="data:image/jpeg;base64,{avatar_b64}" x="74" y="84" width="128" height="128" clip-path="url(#avatarClip)" preserveAspectRatio="xMidYMid slice"/>
  <rect x="74" y="84" width="128" height="128" rx="4" fill="url(#scanlines)" opacity="0.35"/>

  <text x="28" y="246" fill="#6b7a86" font-size="10.5" class="mono">┌─[<tspan fill="#34d399">darkstar</tspan>][<tspan fill="#38bdf8">Yui</tspan>][<tspan fill="#fbbf24">±</tspan>][<tspan fill="#34d399">main ✓</tspan>]</text>
  <text x="28" y="268" fill="#6b7a86" font-size="12" class="mono">└─▪ <tspan fill="#e6edf3" font-weight="700">{login.lower()} ({name})</tspan></text>
  <rect x="234" y="256" width="8" height="14" fill="#34d399" class="blink"/>

  <rect x="274" y="48" width="590" height="240" rx="6" fill="#0c1216" stroke="#1b2a30" stroke-width="1"/>
  <text x="288" y="66" fill="#34d399" font-size="11" class="mono">[pane 1: neofetch --github]</text>

  <text x="292" y="96" fill="#38bdf8" font-size="14" font-weight="700" class="mono">{login.lower()}@github.com</text>
  <line x1="292" y1="106" x2="844" y2="106" stroke="#1b2a30" stroke-width="1"/>

  <text x="292" y="128" fill="#34d399" font-size="12.5" class="mono">user</text>
  <text x="380" y="128" fill="#e6edf3" font-size="12.5" font-weight="700" class="mono">{name} (@{login.lower()})</text>

  <text x="292" y="150" fill="#34d399" font-size="12.5" class="mono">bio</text>
  <text x="380" y="150" fill="#c9d1d9" font-size="12.5" class="mono">{bio}</text>

  <text x="292" y="172" fill="#34d399" font-size="12.5" class="mono">stack</text>
  <text x="380" y="172" fill="#c9d1d9" font-size="12.5" class="mono">{html.escape(stack_str)}</text>

  <text x="292" y="194" fill="#34d399" font-size="12.5" class="mono">repos</text>
  <text x="380" y="194" fill="#e6edf3" font-size="12.5" class="mono">{public_repos} public  ·  <tspan fill="#fbbf24">★ {total_stars} stars</tspan></text>

  <text x="292" y="216" fill="#34d399" font-size="12.5" class="mono">social</text>
  <text x="380" y="216" fill="#c9d1d9" font-size="12.5" class="mono">{followers} followers  ·  {location}</text>

  <text x="292" y="238" fill="#34d399" font-size="12.5" class="mono">web</text>
  <text x="380" y="238" fill="#38bdf8" font-size="12.5" class="mono">{web_display}</text>

  <rect x="292" y="256" width="18" height="10" rx="2" fill="#1f2937"/>
  <rect x="313" y="256" width="18" height="10" rx="2" fill="#ef4444"/>
  <rect x="334" y="256" width="18" height="10" rx="2" fill="#34d399"/>
  <rect x="355" y="256" width="18" height="10" rx="2" fill="#fbbf24"/>
  <rect x="376" y="256" width="18" height="10" rx="2" fill="#38bdf8"/>
  <rect x="397" y="256" width="18" height="10" rx="2" fill="#a78bfa"/>
  <rect x="418" y="256" width="18" height="10" rx="2" fill="#2dd4bf"/>
  <rect x="439" y="256" width="18" height="10" rx="2" fill="#e6edf3"/>
  <text x="844" y="265" text-anchor="end" fill="#52606d" font-size="11" class="mono">shell: bash_it (zork) · live api</text>

  <path d="M1 300H879V319C879 324.523 874.523 329 869 329H11C5.477 329 1 324.523 1 319V300Z" fill="#0d1317"/>
  <line x1="1" y1="300" x2="879" y2="300" stroke="#1b2a30" stroke-width="1"/>
  <rect x="16" y="305" width="66" height="18" rx="3" fill="#34d399"/>
  <text x="49" y="318" text-anchor="middle" fill="#071013" font-size="11" font-weight="700" class="mono">NORMAL</text>
  <text x="94" y="318" fill="#8b949e" font-size="11" class="mono">0:profile*   1:repos   2:activity   3:connect</text>
  <text x="862" y="318" text-anchor="end" fill="#6b7a86" font-size="11" class="mono">UTF-8 | LIVE | 100%</text>

  <rect x="1" y="1" width="878" height="328" rx="10" fill="url(#scanlines)" opacity="0.28"/>
</svg>'''


def render_section_01(public_repos: int) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="36" viewBox="0 0 880 36" fill="none">
  <rect x="1" y="1" width="878" height="34" rx="6" fill="#0d1317" stroke="#1b2a30" stroke-width="1"/>
  <rect x="12" y="8" width="48" height="20" rx="4" fill="#132622" stroke="#1e463a" stroke-width="1"/>
  <text x="36" y="22" text-anchor="middle" fill="#34d399" font-size="11" font-weight="700" font-family="{FONT}">[01]</text>
  <text x="70" y="22" fill="#e6edf3" font-size="12" font-weight="700" letter-spacing="1" font-family="{FONT}">SELECTED REPOSITORIES</text>
  <text x="864" y="22" text-anchor="end" fill="#6b7a86" font-size="11" font-family="{FONT}">{public_repos} PUBLIC REPOS</text>
</svg>'''


def render_repo_card(idx: int, repo: dict) -> str:
    name = html.escape(repo["name"])
    lang = html.escape((repo.get("primaryLanguage") or {}).get("name") or "Code")
    homepage = (repo.get("homepageUrl") or "").strip()
    url_line = re.sub(r"^https?://", "", homepage or repo["url"]).rstrip("/")
    if len(url_line) > 46:
        url_line = url_line[:43] + "..."
    url_line = html.escape(url_line)
    d1, d2 = wrap_two_lines(repo.get("description") or "", 52)
    d1_esc, d2_esc = html.escape(d1), html.escape(d2)
    stars = repo["stargazerCount"]
    forks = repo["forkCount"]

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="430" height="168" viewBox="0 0 430 168" fill="none">
  <rect x="1" y="1" width="428" height="166" rx="8" fill="#0d1317" stroke="#1d2b32" stroke-width="1.2"/>
  <rect x="1" y="1" width="428" height="32" rx="8" fill="#11191f"/>
  <line x1="1" y1="33" x2="429" y2="33" stroke="#1d2b32" stroke-width="1"/>
  <rect x="14" y="14" width="6" height="6" rx="1" fill="#34d399"/>
  <text x="28" y="21" fill="#e6edf3" font-size="12.5" font-weight="700" font-family="{FONT}">[{idx}] {name}</text>
  <text x="414" y="21" text-anchor="end" fill="#6b7a86" font-size="11.5" font-family="{FONT}">{lang}</text>

  <text x="16" y="58" fill="#38bdf8" font-size="12" font-family="{FONT}">&gt; {url_line}</text>
  <text x="16" y="84" fill="#9ca3af" font-size="11.5" font-family="{FONT}">{d1_esc}</text>
  <text x="16" y="102" fill="#9ca3af" font-size="11.5" font-family="{FONT}">{d2_esc}</text>

  <line x1="14" y1="132" x2="416" y2="132" stroke="#18242a" stroke-width="1"/>
  <text x="16" y="152" fill="#6b7a86" font-size="11" font-family="{FONT}">{lang}  ·  <tspan fill="#fbbf24">★ {stars}</tspan>  ·  Forks {forks}  ·  OSS</text>
</svg>'''


def render_shooter(weeks: list[dict], total_contribs: int, total_stars: int, streak: int) -> str:
    cells = []
    for w_idx, w in enumerate(weeks[-52:]):
        for d_idx, day in enumerate(w["contributionDays"]):
            x = 58 + w_idx * 15
            y = 54 + d_idx * 15
            col = level_color(day["contributionCount"])
            cells.append(f'<rect x="{x}" y="{y}" width="11" height="11" rx="2" fill="{col}"/>')
    cells_svg = "\n  ".join(cells)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="236" viewBox="0 0 880 236" fill="none">
  <defs>
    <pattern id="scanlines2" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="2" fill="#000000" fill-opacity="0.16"/>
    </pattern>
    <style>
      .mono {{ font-family: {FONT}; }}
      .laser {{ animation: shoot 2.2s linear infinite; }}
      @keyframes shoot {{
        0% {{ transform: translateY(0px); opacity: 1; }}
        80% {{ transform: translateY(-95px); opacity: 0.9; }}
        100% {{ transform: translateY(-105px); opacity: 0; }}
      }}
    </style>
  </defs>

  <rect x="1" y="1" width="878" height="234" rx="10" fill="#0c1216" stroke="#1e2d34" stroke-width="1.5"/>
  <path d="M1 7C1 3.686 3.686 1 7 1H873C876.314 1 879 3.686 879 7V34H1V7Z" fill="#121a20"/>
  <line x1="1" y1="34" x2="879" y2="34" stroke="#1e2d34" stroke-width="1"/>
  <rect x="14" y="9" width="22" height="17" rx="3" fill="#132622" stroke="#1e463a" stroke-width="1"/>
  <text x="25" y="21" text-anchor="middle" fill="#34d399" font-size="10.5" font-weight="700" class="mono">&gt;_</text>
  <text x="46" y="22" fill="#c9d1d9" font-size="12" font-weight="700" class="mono">[space shooter]</text>
  <text x="166" y="22" fill="#52606d" font-size="11" class="mono">~/github/activity</text>
  <text x="794" y="22" text-anchor="end" fill="#52606d" font-size="11" class="mono">#darkstar085 · LIVE SVG</text>
  <line x1="812" y1="18" x2="820" y2="18" stroke="#6b7a86" stroke-width="1.4" stroke-linecap="round"/>
  <rect x="831" y="13.5" width="9" height="9" rx="1" stroke="#6b7a86" stroke-width="1.3"/>
  <path d="M852 13.5L860 21.5M860 13.5L852 21.5" stroke="#6b7a86" stroke-width="1.4" stroke-linecap="round"/>

  <text x="20" y="79" fill="#52606d" font-size="10.5" class="mono">MON</text>
  <text x="20" y="109" fill="#52606d" font-size="10.5" class="mono">WED</text>
  <text x="20" y="139" fill="#52606d" font-size="10.5" class="mono">FRI</text>

  {cells_svg}

  <rect x="528" y="158" width="3" height="10" rx="1.5" fill="#39d353" class="laser"/>
  <text x="530" y="192" text-anchor="middle" fill="#34d399" font-size="14" font-weight="700" class="mono">&lt;[A]&gt;</text>

  <line x1="16" y1="204" x2="864" y2="204" stroke="#18242a" stroke-width="1"/>
  <rect x="18" y="214" width="6" height="6" rx="1" fill="#34d399"/>
  <text x="32" y="221" fill="#6b7a86" font-size="11" class="mono">GITHUB GRAPHQL · 52W × 7D · {total_contribs:,} CONTRIBUTIONS</text>
  <text x="862" y="221" text-anchor="end" fill="#6b7a86" font-size="11" class="mono">STREAK <tspan fill="#34d399">{streak}D</tspan>  ·  STARS <tspan fill="#fbbf24">{total_stars}</tspan>  ·  STATUS <tspan fill="#34d399">ACTIVE</tspan></text>

  <rect x="1" y="1" width="878" height="234" rx="10" fill="url(#scanlines2)" opacity="0.25"/>
</svg>'''


def update_readme_repos(top4: list[dict]) -> None:
    content = README.read_text(encoding="utf-8")
    lines = "\n".join(
        f'  <a href="{r["url"]}"><img src="assets/repo-{i}.svg" alt="{html.escape(r["name"])}" width="49%" /></a>'
        for i, r in enumerate(top4, start=1)
    )
    pattern = re.compile(
        r'(<img src="assets/section-01\.svg"[^\n]*\n</p>\s*\n\s*<p align="center">\n)(.*?)(\n</p>)',
        re.DOTALL,
    )
    updated, count = pattern.subn(rf"\1{lines}\3", content, count=1)
    if count == 1 and updated != content:
        README.write_text(updated, encoding="utf-8")


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN or GH_TOKEN is required")

    resp = fetch_json("https://api.github.com/graphql", token, {"query": QUERY, "variables": {"login": LOGIN}})
    if "errors" in resp:
        raise RuntimeError(f"GitHub GraphQL error: {resp['errors']}")
    user = resp["data"]["user"]

    repos_all = user["repositories"]["nodes"]
    public_repos = user["repositories"]["totalCount"]
    total_stars = sum(r["stargazerCount"] for r in repos_all)

    active = [r for r in repos_all if not r["isArchived"] and r["name"].lower() != LOGIN.lower()]
    with_desc = [r for r in active if (r.get("description") or "").strip()]
    pool = with_desc if len(with_desc) >= 4 else active
    top4 = sorted(pool, key=lambda r: r["pushedAt"], reverse=True)[:4]

    avatar_url = user["avatarUrl"] + ("&s=128" if "?" in user["avatarUrl"] else "?s=128")
    avatar_b64 = base64.b64encode(fetch_bytes(avatar_url)).decode("ascii")

    cal = user["contributionsCollection"]["contributionCalendar"]
    stack_str = compute_stack(repos_all)
    streak = compute_streak(cal["weeks"])
    (ASSETS / "terminal-hero.svg").write_text(
        render_hero(user, total_stars, public_repos, stack_str, avatar_b64), encoding="utf-8"
    )
    (ASSETS / "section-01.svg").write_text(render_section_01(public_repos), encoding="utf-8")
    for idx, repo in enumerate(top4, start=1):
        (ASSETS / f"repo-{idx}.svg").write_text(render_repo_card(idx, repo), encoding="utf-8")
    (ASSETS / "contrib-shooter.svg").write_text(
        render_shooter(cal["weeks"], cal["totalContributions"], total_stars, streak), encoding="utf-8"
    )
    update_readme_repos(top4)
    print(f"Updated profile SVGs: {public_repos} repos, {total_stars} stars, {cal['totalContributions']} contribs, {streak}d streak")


if __name__ == "__main__":
    main()
