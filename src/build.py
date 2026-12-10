import base64, pathlib
src = pathlib.Path(__file__).parent
html = (src / "template.html").read_text()
for name in ("background", "people", "text"):
    data = base64.b64encode((src / f"{name}.webp").read_bytes()).decode()
    html = html.replace("{{%s}}" % name, "data:image/webp;base64," + data)
html = html.replace("{{ids}}", "data:image/png;base64," + base64.b64encode((src / "ids.png").read_bytes()).decode())
(src.parent / "index.html").write_text(html)
