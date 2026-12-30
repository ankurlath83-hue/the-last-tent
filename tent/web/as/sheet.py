import sys
from PIL import Image
n=sys.argv[1:];o=Image.new('RGB',(844*2,390*((len(n)+1)//2)))
for i,k in enumerate(n):
    try:o.paste(Image.open(f'as/s_{k}.png').convert('RGB'),(i%2*844,i//2*390))
    except Exception as e:print(k,e)
o.save('as/sheet.jpg',quality=88)
