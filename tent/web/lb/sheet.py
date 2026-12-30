import sys
from PIL import Image
I=[Image.open(f'lb/s_{n}.png').convert('RGB') for n in sys.argv[1:]];w,h=I[0].size;c=2;o=Image.new('RGB',(w*c,h*(-(-len(I)//c))))
for i,k in enumerate(I):o.paste(k,(w*(i%c),h*(i//c)))
o.save('lb/sheet.jpg',quality=88)
