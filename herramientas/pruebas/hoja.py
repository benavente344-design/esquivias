import sys
from PIL import Image
o,*f=sys.argv[1:];n=(len(f)+1)//2
S=Image.new('RGB',(1688,440*n))
for k,i in enumerate(f):S.paste(Image.open(i).resize((844,440)),(k%2*844,k//2*440))
S.save(o,quality=88)
