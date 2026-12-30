from PIL import Image
o=Image.new('RGB',(1688,1168))
for i,n in enumerate(('eye','f2','set','lock','note')):o.paste(Image.open(f'ar/s_{n}.png').convert('RGB').resize((844,390)),(844*(i%2),390*(i//2)))
o.save('ar/ui.jpg')