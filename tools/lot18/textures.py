"""Original subtle texture atlases for mobile accessories."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(591);n=512
Y,X=np.mgrid[0:n,0:n]/n
def noise(s):
 a=gaussian_filter(rng.normal(size=(n,n)),s,mode='wrap');return a/(a.std()+1.e-6)
def save(name,a):
 a=np.repeat(np.clip(a[...,None]*255,0,255).astype('uint8'),3,axis=2);Image.fromarray(a).save(name+'.jpg',quality=90)
slow=noise(12);grain=noise(1.0);fine=noise(.38);w=noise(4)
g=np.sin(2*np.pi*(X*25+.22*np.sin(Y*4*np.pi)+.07*slow))
save('woodgrain',.83+.055*slow+.075*g+.037*grain+.022*fine)
# Threads overlap with interlaced rows; less contrast than bark.
a=np.cos(2*np.pi*X*64);b=np.cos(2*np.pi*Y*64);t=((np.floor(X*64)+np.floor(Y*64))%2)
save('woven',.83+.045*(a*(1-t)+b*t)+.024*grain+.020*slow)
save('hide',.87+.035*slow+.029*grain+.018*fine)
save('parchment',.86+.024*slow+.023*w+.014*fine)
save('clay',.87+.036*slow+.034*w+.017*fine)
