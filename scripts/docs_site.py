#!/usr/bin/env python3
"""Prepare a checked-out docs tree for one channel of the combined docs site.

The pages workflow runs this once for the stable tree and once for the beta tree before
`zensical build`. It fills the owner and repository, sets the channel's site name, site URL and
edit links in `zensical.toml`, and writes `.docs-channel/main.html`: the version switcher on both
channels, plus the beta banner and a `noindex` tag on beta. Docs pages are never touched.
"""

import argparse
import re
import sys
import tomllib
from pathlib import Path

CHANNELS = {
    "stable": {"name": "factotum", "branch": "main"},
    "beta": {"name": "factotum beta", "branch": "beta"},
}

STYLE = """<style>
.fct-version{display:inline-flex;gap:.2rem;align-items:center;margin:0 .4rem;font-size:.65rem}
.fct-version a{color:inherit;opacity:.7;padding:.15rem .5rem;border-radius:.6rem;border:1px solid transparent}
.fct-version a:hover{opacity:1}
.fct-version a[aria-current]{opacity:1;font-weight:700;border-color:currentColor}
.md-header__inner>.fct-version{flex-shrink:0}
</style>"""

# The switcher moves into the header and, on a click, keeps the reader on the same page when the
# other channel has it. Home paths come from the link addresses, so nothing is hard-coded. The theme
# keeps the light or dark choice in localStorage under the site path, so each channel has its own
# copy; the script mirrors the choice into the other channel's key to carry it across.
SCRIPT = """<script>
(function(){
  var nav=document.querySelector(".fct-version");
  if(!nav)return;
  var links=nav.querySelectorAll("a");
  var home={};
  for(var i=0;i<links.length;i++){home[links[i].dataset.channel]=new URL(links[i].href).pathname;}
  var cur=location.pathname.indexOf(home.beta)===0?"beta":"stable";
  function place(){
    var inner=document.querySelector(".md-header__inner");
    if(!inner||nav.parentNode===inner)return;
    inner.insertBefore(nav,inner.querySelector(".md-header__option")||inner.querySelector(".md-header__source"));
  }
  function mirror(from,to){
    try{
      var v=localStorage.getItem(home[from]+".__palette");
      if(v!==null)localStorage.setItem(home[to]+".__palette",v);
    }catch(err){}
  }
  function carry(){mirror(cur,cur==="beta"?"stable":"beta");}
  document.addEventListener("change",function(e){
    if(e.target.closest&&e.target.closest("[data-md-component=palette]"))setTimeout(carry,0);
  });
  place();
  if(typeof document$!=="undefined")document$.subscribe(place);
  function onSwitch(e){
    var a=e.target.closest("a");
    if(!a||a.getAttribute("aria-current"))return;
    var other=a.dataset.channel;
    mirror(cur,other);
    if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||e.button)return;
    e.preventDefault();
    e.stopPropagation();
    var rest=location.pathname.slice(home[cur].length);
    var target=home[other]+rest+location.search+location.hash;
    var fallback=a.href;
    fetch(home[other]+rest,{method:"HEAD"}).then(function(r){location.href=r.ok?target:fallback;},function(){location.href=fallback;});
  }
  nav.addEventListener("click",onSwitch);
  nav.addEventListener("auxclick",onSwitch);
})();
</script>"""


def template(channel, stable_home, beta_home):
    homes = {"stable": stable_home, "beta": beta_home}
    current = ' aria-current="page"'
    links = "\n".join(
        f'  <a href="{homes[c]}" data-channel="{c}"{current if c == channel else ""}>{c}</a>'
        for c in ("stable", "beta")
    )
    nav = f'<nav class="fct-version" aria-label="version">\n{links}\n</nav>'
    parts = ['{% extends "base.html" %}']
    if channel == "beta":
        parts.append(
            "{% block announce %}you are reading the beta docs, for unreleased changes. "
            f'<a href="{stable_home}">stable docs</a>{{% endblock %}}'
        )
    head = '<meta name="robots" content="noindex">\n' if channel == "beta" else ""
    parts.append("{% block extrahead %}{{ super() }}\n" + head + STYLE + "{% endblock %}")
    parts.append("{% block header %}{{ super() }}\n" + nav + "{% endblock %}")
    parts.append("{% block scripts %}{{ super() }}\n" + SCRIPT + "{% endblock %}")
    return "\n".join(parts) + "\n"


def set_value(config, key, value):
    pattern = re.compile(rf'(?m)^{key}\s*=\s*".*"\s*$')
    if not pattern.search(config):
        raise ValueError(f"zensical.toml has no {key} line")
    return pattern.sub(lambda _: f'{key} = "{value}"', config, count=1)


def prepare(channel, tree, owner, repo):
    info = CHANNELS[channel]
    if not (re.fullmatch(r"[A-Za-z0-9._-]+", owner) and re.fullmatch(r"[A-Za-z0-9._-]+", repo)):
        raise ValueError("owner and repo may only use letters, digits, dots, hyphens and underscores")
    config_path = tree / "zensical.toml"
    config = config_path.read_text()
    if re.search(r"(?m)^\s*custom_dir\s*=", config):
        raise ValueError("zensical.toml already sets custom_dir, which the docs channel needs")
    if (tree / "docs" / "beta").exists():
        raise ValueError("docs/beta exists and would collide with the beta docs path")
    stable_home = f"https://{owner}.github.io/{repo}/"
    beta_home = stable_home + "beta/"
    names = {"OWNER": owner, "REPO": repo}
    config = re.sub(r"OWNER|REPO", lambda match: names[match.group()], config)
    config = set_value(config, "site_name", info["name"])
    config = set_value(config, "site_url", beta_home if channel == "beta" else stable_home)
    config = set_value(config, "edit_uri", f"edit/{info['branch']}/docs/")
    if "[project.theme]\n" not in config:
        raise ValueError("zensical.toml has no [project.theme] section")
    config = config.replace("[project.theme]\n", '[project.theme]\ncustom_dir = ".docs-channel"\n', 1)
    tomllib.loads(config)
    config_path.write_text(config)
    channel_dir = tree / ".docs-channel"
    channel_dir.mkdir(exist_ok=True)
    (channel_dir / "main.html").write_text(template(channel, stable_home, beta_home))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--channel", required=True, choices=sorted(CHANNELS))
    parser.add_argument("--tree", required=True, type=Path)
    parser.add_argument("--owner", required=True)
    parser.add_argument("--repo", required=True)
    args = parser.parse_args(argv)
    try:
        prepare(args.channel, args.tree, args.owner, args.repo)
    except (OSError, ValueError) as error:
        print(f"docs_site: {error}", file=sys.stderr)
        return 1
    print(f"prepared {args.tree} for the {args.channel} docs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
