import os
import shutil

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "keyframes.jpg")
out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")
shutil.copyfile(SRC, out)
os.chmod(out, 0o644)
# sanity: the sheet must be a non-empty JPEG before we hand it in
with open(out, "rb") as fh:
    head = fh.read(3)
assert head[:2] == b"\xff\xd8", "entry.png is not a JPEG sheet"
assert os.path.getsize(out) > 0, "entry.png is empty"
print(out)
