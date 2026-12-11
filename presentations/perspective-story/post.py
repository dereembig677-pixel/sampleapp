"""Add Morph transitions to every slide and de-duplicate identical media in a .pptx (in place)."""
import hashlib, re, sys, zipfile, shutil, os

src = sys.argv[1]
dur = sys.argv[2] if len(sys.argv) > 2 else "1600"
tmp = src + ".tmp"

MORPH = ('<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006">'
         '<mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" '
         'xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" Requires="p159">'
         f'<p:transition spd="slow" p14:dur="{dur}"><p159:morph option="byObject"/></p:transition></mc:Choice>'
         '<mc:Fallback><p:transition spd="slow"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>')

zin = zipfile.ZipFile(src)
names = zin.namelist()
data = {n: zin.read(n) for n in names}
zin.close()

# --- media dedupe
canon, drop = {}, {}
for n in sorted(x for x in names if x.startswith("ppt/media/")):
    h = hashlib.sha1(data[n]).hexdigest()
    if h in canon:
        drop[os.path.basename(n)] = os.path.basename(canon[h])
    else:
        canon[h] = n
for n in names:
    if n.endswith(".rels") and "ppt/" in n:
        t = data[n].decode("utf8")
        t2 = re.sub(r'Target="\.\./media/([^"]+)"', lambda m: f'Target="../media/{drop.get(m.group(1), m.group(1))}"', t)
        data[n] = t2.encode("utf8")

# --- morph transitions
for n in names:
    if re.match(r"ppt/slides/slide\d+\.xml$", n):
        t = data[n].decode("utf8")
        if "p159:morph" not in t:
            t = t.replace("</p:clrMapOvr>", "</p:clrMapOvr>" + MORPH, 1) if "</p:clrMapOvr>" in t else t.replace("</p:cSld>", "</p:cSld>" + MORPH, 1)
        data[n] = t.encode("utf8")

zout = zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED)
for n in names:
    if n.startswith("ppt/media/") and os.path.basename(n) in drop:
        continue
    zout.writestr(n, data[n])
zout.close()
shutil.move(tmp, src)
print(f"morph on all slides; removed {len(drop)} duplicate media files; size {os.path.getsize(src)/1e6:.1f} MB")
