from PIL import Image
import os
rows=[(0,3),(3,3),(1,4),(2,4),(4,3),(5,2)];c=Image.new('RGB',(300*7,400*3))
x=y=0
for k,(r,n) in enumerate(rows):
    for i in range(n):c.paste(Image.open(f'm{r}_{i}.png').convert('RGB'),(((0 if k%2==0 else rows[k-1][1])+i)*300,(k//2)*400))
c.save('m.jpg',quality=88)
