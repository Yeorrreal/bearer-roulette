import base64, pathlib
src = pathlib.Path(__file__).parent
html = (src / "template.html").read_text()
for name in ("background", "people", "text"):
    data = base64.b64encode((src / f"{name}.webp").read_bytes()).decode()
    html = html.replace("{{%s}}" % name, "data:image/webp;base64," + data)
(src.parent / "index.html").write_text(html)
