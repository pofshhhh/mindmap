# mindmap

Turns an Obsidian vault into a dark-mode mind map you open in the browser: folders → notes → the `[[links]]` in each note.

```
python mindmap.py "C:\path\to\your vault"
```

Leave out the path and it uses `~/Documents/Obsidian Vault`. It writes `mindmap.html` next to the script. Click a dot to fold or unfold a branch, click a name to open the note in Obsidian. Rerun it after adding notes.

Needs Python 3 and internet (the map is drawn by [markmap](https://markmap.js.org) from a CDN).
