#!/bin/bash
# tools/sheet.sh out.jpg a.jpg b.jpg ... : contact sheet, two across
o=$1; shift; montage "$@" -tile 2x -geometry 900x+4+4 "$o" 2>/dev/null || python3 - "$o" "$@" <<'P'
import sys; from PIL import Image
o,*f=sys.argv[1:]; I=[Image.open(x).convert('RGB') for x in f]; w=900; h=int(w*I[0].height/I[0].width); S=Image.new('RGB',(w*2,h*((len(I)+1)//2)))
for i,x in enumerate(I): S.paste(x.resize((w,h)),((i%2)*w,(i//2)*h))
S.save(o,quality=85)
P
