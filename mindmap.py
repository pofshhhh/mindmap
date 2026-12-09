# Builds mindmap.html: every note in the vault as a mind map (folders -> notes -> the [[links]] in each note).
# Usage: python mindmap.py ["path/to/vault"]   then open mindmap.html (written next to this script).
# Click a dot to fold/unfold, click a name to open it in Obsidian.
# shortcut: loads markmap from a CDN, so the page needs internet; vendor the JS if it must work offline.
import html, os, re, sys, urllib.parse

vault = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/Documents/Obsidian Vault"))
assert os.path.isdir(vault), f"vault not found: {vault}"
vault_name = os.path.basename(vault)
SKIP = {".git", ".obsidian", ".trash", "Templates", "Attachments"}
WIKILINK = re.compile(r"\[\[([^\]|#^]+)")


def link(label, file):
    url = f"obsidian://open?vault={urllib.parse.quote(vault_name)}&file={urllib.parse.quote(file)}"
    label = re.sub(r"([\[\]\\])", r"\\\1", label)  # keep note titles from breaking the markdown link
    return f"[{label}]({url})"


def walk(folder, depth):
    lines = []
    entries = sorted(os.listdir(folder), key=str.lower)
    for name in entries:
        path = os.path.join(folder, name)
        if os.path.isdir(path) and name not in SKIP:
            sub = walk(path, depth + 1)
            if sub:
                count = sum("](obsidian:" in l and "- [→" not in l for l in sub)  # notes, not their links
                lines.append(f"{'  ' * depth}- **{name}** ({count})")
                lines += sub
    for name in entries:
        if name.endswith(".md"):
            rel = os.path.relpath(os.path.join(folder, name), vault).replace("\\", "/")[:-3]
            lines.append(f"{'  ' * depth}- {link(name[:-3], rel)}")
            text = open(os.path.join(folder, name), encoding="utf-8", errors="replace").read()
            for target in dict.fromkeys(t.strip() for t in WIKILINK.findall(text)):
                lines.append(f"{'  ' * (depth + 1)}- {link('→ ' + target, target)}")
    return lines


def build():
    md = "---\nmarkmap:\n  initialExpandLevel: 2\n  colorFreezeLevel: 2\n---\n# " + vault_name + "\n" + "\n".join(walk(vault, 0))
    md = md.replace("<", "&lt;")  # a note title can't close the <script> template
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(vault_name)} mind map</title>
<style>html,body{{margin:0;height:100%;overflow:hidden;font-family:system-ui,sans-serif;background:#1e1e1e;color:#ddd}}body .markmap{{--markmap-text-color:#ddd;--markmap-a-color:#7aa2f7;--markmap-a-hover-color:#a9c1ff;--markmap-circle-open-bg:#1e1e1e;--markmap-code-bg:#2a2a2a;--markmap-code-color:#ddd}}.markmap{{width:100%;height:100vh}}.markmap>svg{{width:100%;height:100%}}</style>
<script src="https://cdn.jsdelivr.net/npm/markmap-autoloader@0.18"></script>
</head><body><div class="markmap"><script type="text/template">
{md}
</script></div></body></html>
"""


if __name__ == "__main__":
    page = build()
    assert "</script></div>" in page and page.count("</script>") == 2, "a note title broke the template"
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mindmap.html")
    open(out, "w", encoding="utf-8").write(page)
    print(f"wrote {out} ({page.count('obsidian://open')} nodes)")
