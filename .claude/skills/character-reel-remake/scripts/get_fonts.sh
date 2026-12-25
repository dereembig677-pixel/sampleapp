#!/bin/bash
# get_fonts.sh fa|en  -> scene/fonts/. The Persian fonts are the user's licensed files, so they are fetched, never bundled or committed.
cd "$(dirname "$0")"; F=scene/fonts; mkdir -p $F
if [ "$1" = en ]; then
  cp /usr/share/fonts/opentype/inter/InterDisplay-{Light,Regular,Medium,ExtraBold,Black}.otf $F/ 2>/dev/null || echo "Inter Display missing: apt-get install fonts-inter, or take the static OTFs from github.com/rsms/inter/releases"
  curl -sfL -o $F/Italianno-Regular.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/italianno/Italianno-Regular.ttf || echo "Italianno missing"
else
  mkdir -p fonts_zip
  if [ ! -s fonts_zip/f.zip ]; then
    [ -n "$PERSIAN_FONTS_DRIVE_ID" ] || { echo "FONTS MISSING: set PERSIAN_FONTS_DRIVE_ID to the Drive file id of the user's font zip (ask the user), or save the zip as $PWD/fonts_zip/f.zip, then run: bash get_fonts.sh fa"; exit 1; }
    curl -sfL -o fonts_zip/f.zip "https://drive.usercontent.google.com/download?id=$PERSIAN_FONTS_DRIVE_ID&export=download&confirm=t"
  fi
  python3 -I - "$PWD/fonts_zip/f.zip" "$PWD/$F" "$PWD/fonts_zip/all" <<'P'
import sys,zipfile,os,io
src,dst,al=sys.argv[1:];os.makedirs(al,exist_ok=True)
want={'peyda-light.ttf','Peyda-Regular.ttf','Peyda-Medium.ttf','Peyda-Black.ttf','Hediyeh.ttf'};got=set()
def walk(z,depth=0):
    for i in z.infolist():
        # names are UTF-8 without the flag; use the base name only, so no path in the archive is ever followed
        n=i.filename if i.flag_bits&0x800 else i.filename.encode('cp437','replace').decode('utf8','replace');b=os.path.basename(n)
        if b.lower().endswith(('.ttf','.otf')) and not b.startswith('._') and '/Vazirmatn/' not in n:
            d=z.read(i);open(os.path.join(al,b.replace(' ','_')),'wb').write(d)
            if b in want: open(os.path.join(dst,b),'wb').write(d);got.add(b)
        elif b.lower().endswith('.zip') and depth==0 and i.file_size<4e7: walk(zipfile.ZipFile(io.BytesIO(z.read(i))),1)
walk(zipfile.ZipFile(src));print('fonts:',sorted(got),'MISSING:',sorted(want-got),'| every font of the folder is in fonts_zip/all')
P
fi
