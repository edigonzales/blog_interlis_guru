"""Download and verify the latest published executable Thoth Blog snapshot."""
import hashlib
import re
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree

base = "https://jars.interlis.guru/snapshots/guru/interlis/thoth-blog/0.0.1-SNAPSHOT"


def fetch(name):
    with urlopen(base + "/" + name, timeout=120) as response:
        return response.read()


metadata = ElementTree.fromstring(fetch("maven-metadata.xml"))
version, = [entry.findtext("value") for entry in metadata.findall("./versioning/snapshotVersions/snapshotVersion")
            if entry.findtext("classifier") == "all" and entry.findtext("extension") == "jar"]
if not re.fullmatch(r"0\.0\.1-\d{8}\.\d{6}-\d+", version):
    raise SystemExit("Invalid snapshot version")
name = f"thoth-blog-{version}-all.jar"
expected = fetch(name + ".sha256").decode().strip().lower()
jar = fetch(name)
if hashlib.sha256(jar).hexdigest() != expected:
    raise SystemExit("Invalid snapshot SHA-256")
Path("build").mkdir(exist_ok=True)
Path("build/thoth-blog.jar").write_bytes(jar)
print("Downloaded", name, "SHA-256", expected)
