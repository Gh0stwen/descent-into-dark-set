# token art: re-centre each subject inside the part of the token frame that stays visible
import cv2,numpy as np
R='/home/claude/descent-into-dark-set/art/'
B={ # subject box in a 478x350 view (snake: 302x350), has rules text?
'dark-archer':((85,12,412,350),1),'infernal-spawn':((90,18,392,326),0),'living-dead':((165,0,312,350),0),'nega-nemesis':((110,8,425,350),0),'snake':((10,92,292,258),0),'fadin':((140,8,338,346),1),'genean-token':((120,10,352,350),1),'baruvi':((95,18,385,336),1),'varm':((65,25,415,330),0),'lardis':((65,30,415,322),0),'high-skeleton':((30,75,310,336),0),'nega-falt':((95,40,385,305),1)}
for k,(b,t) in B.items():
    im=cv2.imread(f'/tmp/tokorig/{k}.jpg'); h,w=im.shape[:2]; s=h/350; x0,y0,x1,y1=[v*s for v in b]
    W,H=(1180,1040) if t else (1040,1230); L,T,Rr,Bt=(.07*W,.15*H,.93*W,.80*H) if t else (.06*W,.16*H,.94*W,.94*H)
    if b[3]>=345: Bt={'fadin':.77,'dark-archer':.82,'genean-token':.88}.get(k,.93 if t else 1.0)*H; T=(.14 if t else .15)*H
    z=min((Rr-L)/(x1-x0),(Bt-T)/(y1-y0)); 
    if k=='living-dead': z*=1.0
    ox=(L+Rr)/2-z*(x0+x1)/2; oy=(Bt-z*y1) if b[3]>=345 else (T+Bt)/2-z*(y0+y1)/2
    A=np.float32([[z,0,ox],[0,z,oy]])
    fg=cv2.warpAffine(im,A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    m=cv2.warpAffine(np.full((h,w),255,np.uint8),A,(W,H))
    bg=cv2.GaussianBlur(cv2.resize(cv2.GaussianBlur(im,(0,0),45),(W,H)),(0,0),40)
    e=70; m=cv2.copyMakeBorder(m,e,e,e,e,cv2.BORDER_REPLICATE); m[-e-2:]=255 if b[3]>=345 else m[-e-2:]; d=cv2.distanceTransform(m,cv2.DIST_L2,5)[e:-e,e:-e]; a=np.clip(d/60,0,1)[...,None]
    bot=(oy+z*h)<H-2 and b[3]>=345
    cv2.imwrite(R+k+'.jpg',(fg*a+bg*(1-a)).astype('uint8'),[1,92]); print(k,round(z,2))
