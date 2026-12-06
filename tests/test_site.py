"""The website's story pages: the README, split at its <!-- page: ... --> markers by kotatsu/site.py."""
import re

from kotatsu import site
from kotatsu.params import ROOT

README = (ROOT / "README.md").read_text()


def test_story_pages():
    pages = site.story()
    assert [p["id"] for p in pages] == ["overview", "design", "build", "v2", "make"]
    assert all(p["title"] and p["md"].strip() for p in pages)
    home = pages[0]["md"]
    assert "## The rules" in home and "## Where it stands" in home      # home collects two stretches
    assert home.index("## The rules") < home.index("## Where it stands")
    for p in pages:
        assert "<!--" not in p["md"], f"a marker leaked into page {p['id']}"
        assert "](docs/img/" not in p["md"]


def test_github_only_blocks_stay_off_the_site():
    make = next(p for p in site.story() if p["id"] == "make")["md"]
    assert "The website has" in README and "The website has" not in make
    assert "lixo.org/kotatsu/dxf/" in make


def test_story_images_exist_and_have_alt_text():
    images = re.findall(r"!\[([^\]]*)\]\(([^)]+)\)", README)
    assert images
    for alt, path in images:
        assert alt.strip(), f"{path} has no alt text"
        assert (ROOT / path).is_file(), f"{path} is missing"


def test_pages_without_markers():
    pages = site.story("<!-- story -->\nhello ![a](docs/img/x.png)\n<!-- /story -->")
    assert pages == [{"id": "overview", "title": "Overview", "md": "\nhello ![a](img/x.png)\n"}]


def test_public_site_does_not_poll():
    js = (ROOT / "web" / "app.js").read_text()
    assert "if (state.data?.dev)" in js and "\npoll();" not in js


def test_every_local_asset_ref_is_versioned_for_cdn():
    for f in (ROOT / "web").iterdir():
        if f.suffix not in (".js", ".html", ".css"):
            continue
        text = f.read_text()
        for m in re.finditer(r"""["']\./([\w./-]+\.(?:js|css))["']""", text):
            line = text[text.rfind("\n", 0, m.start()) + 1 : text.find("\n", m.end())]
            assert site._LOCAL_REF.search(line), f"{f.name}: unversioned local ref: {line.strip()}"
    assert "fea.json${q}" in (ROOT / "web" / "app.js").read_text()
    v3 = (ROOT / "web" / "viewer3d.js").read_text()
    assert "fea.json${q}" in v3 and "heights/${dz}.json${q}" in v3
