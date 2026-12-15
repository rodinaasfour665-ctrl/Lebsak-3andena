"""Supplementary, deterministic image observations; never regression features."""
from io import BytesIO
import numpy as np
from PIL import Image, ImageOps
from sklearn.cluster import KMeans
from src.input_validation import load_image

VERSION = 'classical-image-v1'

def describe(content):
    load_image(content)  # shared size/format validation
    image = ImageOps.exif_transpose(Image.open(BytesIO(content))).convert('RGBA')
    image.thumbnail((160,160))
    rgba = np.asarray(image)
    rgb = rgba[:,:,:3]
    pixels = rgb[rgba[:,:,3]>127]
    if not len(pixels): raise ValueError('The image is completely transparent')
    sample = pixels[::max(1,len(pixels)//8000)].astype(float)
    k = min(5,len(np.unique(sample,axis=0)))
    km = KMeans(n_clusters=k,random_state=42,n_init=3).fit(sample)
    counts = np.bincount(km.labels_,minlength=k)
    palette = []
    for index in np.argsort(-counts):
        color = np.clip(np.rint(km.cluster_centers_[index]),0,255).astype(int)
        palette.append({'hex':'#'+''.join(f'{v:02X}' for v in color),
                        'proportion':float(counts[index]/counts.sum())})
    gray = np.asarray(image.convert('L'),dtype=float)/255
    if min(gray.shape)<3: raise ValueError('Image must be at least 3 by 3 pixels')
    center=gray[1:-1,1:-1]
    lbp=np.zeros(center.shape,dtype=np.uint8)
    for bit,(dy,dx) in enumerate([(-1,-1),(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1)]):
        neighbor=gray[1+dy:gray.shape[0]-1+dy,1+dx:gray.shape[1]-1+dx]
        lbp |= ((neighbor>=center).astype(np.uint8)<<bit)
    q=np.minimum((gray*16).astype(int),15)
    matrix=np.zeros((16,16),float)
    for dy,dx in [(0,1),(1,0),(1,1),(1,-1)]:
        y0,y1=max(0,-dy),min(q.shape[0],q.shape[0]-dy)
        x0,x1=max(0,-dx),min(q.shape[1],q.shape[1]-dx)
        a=q[y0:y1,x0:x1].ravel(); b=q[y0+dy:y1+dy,x0+dx:x1+dx].ravel()
        np.add.at(matrix,(a,b),1);np.add.at(matrix,(b,a),1)
    matrix/=matrix.sum()
    diff=np.arange(16)[:,None]-np.arange(16)[None,:]
    gy,gx=np.gradient(gray); magnitude=np.hypot(gx,gy)
    orientation=np.arctan2(gy,gx)%np.pi
    hist=np.histogram(orientation,bins=8,range=(0,np.pi),weights=magnitude)[0]
    orientation_hist=(hist/hist.sum()).tolist() if hist.sum() else [0.0]*8
    distribution=np.bincount(q.ravel(),minlength=16)/q.size
    entropy=float(-sum(p*np.log2(p) for p in distribution if p>0))
    repeats=[]
    for axis in (0,1):
        for shift in (4,8,16,32):
            if gray.shape[axis]<=shift+2: continue
            a=np.take(gray,range(gray.shape[axis]-shift),axis=axis).ravel()
            b=np.take(gray,range(shift,gray.shape[axis]),axis=axis).ravel()
            if a.std()>1e-8 and b.std()>1e-8: repeats.append(float(np.corrcoef(a,b)[0,1]))
    return {'version':VERSION,'scope':'Visible nontransparent pixels' if np.any(rgba[:,:,3]<255) else 'Image-level palette; background included',
        'palette':palette,'texture':{'glcm_contrast':float((matrix*diff**2).sum()),
        'glcm_homogeneity':float((matrix/(1+diff**2)).sum()),'edge_density':float((magnitude>0.12).mean()),
        'lbp_histogram':(np.bincount(lbp.ravel(),minlength=256)/lbp.size).tolist()},
        'pattern':{'orientation_histogram':orientation_hist,'gray_entropy_bits':entropy,
        'maximum_offset_correlation':max(repeats) if repeats else None},
        'limitations':'Exploratory image measurements, affected by lighting, folds and background. No validated fabric material or semantic pattern classification.'}

def crops(content):
    image=load_image(content);w,h=image.size
    return [image.crop((w//4,0,3*w//4,h//2)),image.crop((w//4,h//2,3*w//4,h))]
