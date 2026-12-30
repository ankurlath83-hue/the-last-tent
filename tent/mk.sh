cd /home/claude/tent
for d in sc ot ax; do (cd $d; sed 's/=900/=480/g;s/samples=16/samples=6/' ../sp/look.py > /tmp/lk.py; python3 /tmp/lk.py 2>&1 | grep "^[0-9]* [0-9]* \["); done
python3 -c "
from PIL import Image
o=Image.new('RGB',(1920,1440))
for j,d in enumerate(('sc','ot','ax')):
    for i in range(4):o.paste(Image.open(f'{d}/v{i}.png').convert('RGB'),(480*i,480*j))
o.save('trio.jpg')"
