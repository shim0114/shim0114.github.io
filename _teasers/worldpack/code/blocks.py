import numpy as np
from textures import IDX,ORDER
ROT=1024
B={}; M=[]   # name->id ; models
def reg(name,kind,tex=None,boxes=None,top=1.0,opaque=True,flags=0):
    B[name]=len(M); M.append(dict(name=name,kind=kind,tex=tex,boxes=boxes or [],top=top,opaque=opaque,flags=flags)); return B[name]
t=lambda n,r=0:IDX[n]+(ROT if r else 0)
def cube(name,side,top=None,bot=None,**k): top=top or side; bot=bot or top; reg(name,1,[t(side),t(side),t(bot),t(top),t(side),t(side)],**k)
reg('air',0,opaque=False)
cube('grass','grass_side','grass_top','dirt'); cube('dirt','dirt'); cube('path','path_side','path_top','dirt',top_h=None) if False else reg('path',1,[t('path_side')]*2+[t('dirt'),t('path_top')]+[t('path_side')]*2,top=15/16)
cube('stone','stone'); cube('cobble','cobble'); cube('mossy','mossy'); cube('planks','planks')
cube('log','log_side','log_top'); reg('logx',1,[t('log_top'),t('log_top'),t('log_side',1),t('log_side',1),t('log_side',1),t('log_side',1)]); reg('logz',1,[t('log_side',1),t('log_side',1),t('log_side'),t('log_side'),t('log_top'),t('log_top')])
cube('slog','slog_side','slog_top'); cube('birch','birch_side','birch_top')
cube('leaves','leaves',opaque=False,flags=1); cube('sleaves','sleaves',opaque=False,flags=1); cube('bleaves','leaves',opaque=False,flags=1)
cube('terra','terra'); cube('sand','sand'); cube('snowy','snow_side','snow','dirt'); cube('snow','snow')
cube('hay','hay_side','hay_top'); reg('hayx',1,[t('hay_top')]*2+[t('hay_side',1)]*4); reg('hayz',1,[t('hay_side',1)]*2+[t('hay_side')]*2+[t('hay_top')]*2)
cube('wool_y','wool_y'); cube('wool_w','wool_w'); cube('smooth','smooth'); cube('furnace','furnace','smooth')
reg('farm',1,[t('dirt')]*3+[t('farm_top')]+[t('dirt')]*2,top=15/16)
cube('lava','lava'); reg('water',4,[t('water')]*6,top=14/16,opaque=False); reg('waterfall',1,[t('wfall')]*6)
def bx(name,boxes,opaque=False,flags=0): reg(name,2,boxes=[(b,[t(x) if isinstance(x,str) else x for x in (tx if isinstance(tx,(list,tuple)) else [tx]*6)]) for b,tx in boxes],opaque=opaque,flags=flags)
P=1/16
half=(0,0,0,1,.5,1)
for m,tx in (('p','planks'),('c','cobble')):
    bx(m+'slab',[(half,tx)]); up={'n':(0,.5,0,1,1,.5),'s':(0,.5,.5,1,1,1),'w':(0,.5,0,.5,1,1),'e':(.5,.5,0,1,1,1),'nw':(0,.5,0,.5,1,.5),'ne':(.5,.5,0,1,1,.5),'sw':(0,.5,.5,.5,1,1),'se':(.5,.5,.5,1,1,1)}
    for k,b in up.items(): bx(f'{m}stair_{k}',[(half,tx),(b,tx)])
bx('sslab',[(half,'smooth')]); bx('wslab_y',[((0,0,0,1,.4,1),'wool_y')]); bx('wslab_w',[((0,0,0,1,.4,1),'wool_w')])
post=((6*P,0,6*P,10*P,1,10*P),'planks'); rx=[((0,6*P,7*P,1,9*P,9*P),'planks'),((0,12*P,7*P,1,15*P,9*P),'planks')]; rz=[((7*P,6*P,0,9*P,9*P,1),'planks'),((7*P,12*P,0,9*P,15*P,1),'planks')]
bx('fence',[post]); bx('fencex',[post]+rx); bx('fencez',[post]+rz)
bx('torch',[((7*P,0,7*P,9*P,7*P,9*P),'dark'),((6.6*P,7*P,6.6*P,9.4*P,10*P,9.4*P),'flame')],flags=2)
for k,(x0,z0,x1,z1) in {'n':(7,0,9,2),'s':(7,14,9,16),'w':(0,7,2,9),'e':(14,7,16,9)}.items(): bx('wtorch_'+k,[((x0*P,3*P,z0*P,x1*P,10*P,z1*P),'dark'),(((x0-.4)*P,10*P,(z0-.4)*P,(x1+.4)*P,13*P,(z1+.4)*P),'flame')],flags=2)
bx('panex',[((0,0,7*P,1,1,9*P),'glass')]); bx('panez',[((7*P,0,0,9*P,1,1),'glass')])
for s in 'ul':
    for k,b in {'n':(0,0,0,1,1,3*P),'s':(0,0,13*P,1,1,1),'w':(0,0,0,3*P,1,1),'e':(13*P,0,0,1,1,1)}.items(): bx(f'door{s}_{k}',[(b,'door_'+s)])
bx('grind',[((4*P,4*P,2*P,12*P,1,14*P),'smooth'),((2*P,0,6*P,4*P,.7,10*P),'dark'),((12*P,0,6*P,14*P,.7,10*P),'dark')])
bx('cauldron',[((0,3*P,0,1,1,2*P),'iron'),((0,3*P,14*P,1,1,1),'iron'),((0,3*P,0,2*P,1,1),'iron'),((14*P,3*P,0,1,1,1),'iron'),((0,3*P,0,1,5*P,1),'iron')])
for n in ('tuft','tall_l','tall_u','wheat','carrot','poppy','daisy','dandy'): reg(n,3,[t(n)]*6,opaque=False)
TINT={IDX['grass_top']:1,IDX['tuft']:1,IDX['tall_l']:1,IDX['tall_u']:1,IDX['leaves']:2,IDX['sleaves']:3,IDX['grass_side']:4}
