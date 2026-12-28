"""South dorm frontage. Reconstructed in the south plan, X east, Y south.

Gate photos supplied by the player, viewed looking north. Roof footprints
traced on the same orthophoto as the rest of the site. Heights are estimates.
"""
from math import pi,cos,sin
from base import palette
from shop07 import snack_shop
from parking08 import car
from scooters08 import scooters

palette.update(gatepave='c4bfb3',gatewalk='a4786b',gateframe='3d484f',
               dormglass='687785',gateboard='a82521',gatewhite='e4e1d9')
WALL='brick'
WHITE='gatewhite'
FRAME='gateframe'
GLASS='dormglass'
STRIPE='#e4d7c5'
RUBBER='#272c31'
YELLOW='#e4a328'

def letters(a,text,x,y,z,size,mat,face='S'):
    a.text(text,x,y,z,size,mat,face)
    curve=a.col.objects[-1].data
    curve.resolution_u=3
    curve.extrude=.016

def residences(a):
    b,t=a.box,a.tube
    a.group('s_frontage','学苑路沿街公寓')
    # Keep the former 17 m break in the centre of the east wing only where
    # the image shows a gap. The shop fits the westernmost gate-side bay.
    for wing,(left,right) in enumerate([(336.,397.),(424.,498.),(513.,591.),(592.,682.)]):
        x=(left+right)/2
        w=right-left
        front=1100.8
        back=1080.8
        foot=4.97
        h=foot+5*3.14
        # An open corner under the first block accepts the actual shop interior.
        bound=380.46 if not wing else right
        b((left+bound)/2,1090.65,0,bound-left,20.22,foot,WALL)
        if not wing:
            b(388.73,1084.68,0,16.54,8.052,4.97,WALL)
            b(388.72,1094.7,4.365,16.47,11.92,.605,WALL)
        b(x,1090.8,foot,w,20,h-foot,WALL)
        b(x,1090.8,h-.29,w+.135,20.135,.173,'ivory')
        b(x,1090.8,h,w+.21,20.24,.21,'slate')
        b(x,1090.8,h+.21,w-.5,19.58,.032,'roof')
        # The two long rows of solar hot-water collectors are visible from above.
        for j in range(int(w/4.1)-1):
            cx=left+4.23+j*4.1
            for row in (1085.3,1096.3):
                b(cx,row,h+.27,3.86,3.4,.194,'#384856')
                b(cx,row-1.57,h+.47,3.74,.38,.27,'metal')
                b(cx,row,h+.463,.055,3.12,.036,'slate')
        n=round((w-.08)/3.61)
        pitch=(w-.08)/n
        for level in range(5):
            z=foot+level*3.14
            b(x,front+.035,z+.028,w,.114,.118,STRIPE)
            b(x,front+.103,z+.508,w,.319,.087,WHITE)
            b(x,front+.073,z+2.57,w,.226,.101,WHITE)
            b(x,back-.073,z+.65,w,.16,.105,STRIPE)
            for j in range(n):
                cx=left+.04+(j+.5)*pitch
                b(cx,front+.091,z+.603,pitch-.049,.143,1.962,GLASS)
                b(cx,front+.183,z+1.965,pitch,.064,.066,WHITE)
                b(cx,back-.035,z+.786,pitch-.88,.119,1.76,'pane')
                b(cx,back-.102,z+.736,pitch-.761,.201,.099,'rim')
                b(cx,back-.129,z+.81,.06,.053,1.71,WHITE)
                # Vary the half-drawn blinds, window opening and condenser positions.
                seq=(j*17+level*11+wing*3)%13
                for pane in range(4):
                    u=cx+(pane-2)*pitch/4
                    b(u,front+.179,z+.587,.066,.078,2.,WHITE)
                    if (pane+seq)%7==0:
                        b(u+pitch/8,front+.174,z+.61,pitch/4-.083,.019,1.31,RUBBER)
                    elif pane in (0,3) and (seq+pane)%4==1:
                        b(u+pitch/8,front+.172,z+.603,pitch/4-.08,.022,1.32,
                          ('#b7b2ab','#aebbbf','#8d959c','#726e6c')[seq%4])
                if seq%6!=4:
                    ax=cx+pitch*.24
                    b(ax,front+.358,z+.179,.828,.416,.553,'#c8c8c0')
                    b(ax,front+.579,z+.203,.728,.024,.493,'#8b959b')
                    if wing<2:
                        t((ax-.091,front+.578,z+.45),(ax-.091,front+.619,z+.45),.216,FRAME,12)
                        for k in (-2,-1,0,1,2):
                            b(ax-.091,front+.626,z+.45+k*.065,.39,.018,.023,'#b1b7b4')
                        for side in (-1,1):
                            b(ax+side*.292,front+.343,z+.126,.034,.5,.054,'metal')
        # Red end walls with white floor bands and recessed stair window strip.
        for side,u in ((-1,left),(1,right)):
            for level in range(1,6):
                b(u+side*.042,1090.8,foot+(level-1)*3.14,.104,20.15,.132,STRIPE)
            if wing>=2:continue
            for side2 in (-1,1):
                b(u+side*.126,1090.8+side2*1.58,.22,.342,.578,h-.19,WHITE)
                for f in range(1,6):
                    b(u+side*.126,1090.8+side2*1.58,foot+f*3.14-1.25,.361,.592,.18,WALL)
            for f in range(5):
                height=foot+f*3.14
                b(u+side*.077,1090.8,height+.422,.168,2.6,1.941,'pane')
                for dy in (-1.25,0,1.25):
                    b(u+side*.167,1090.8+dy,height+.392,.085,.066,2.02,WHITE)
                b(u+side*.177,1090.8,height+1.748,.083,2.58,.06,WHITE)
                b(u+side*.18,1090.8,height+.276,.378,2.86,.14,WHITE)
                b(u+side*.098,1099.997,height+.569,.164,1.62,2.02,GLASS)
                for dy in (-.764,0,.764):
                    b(u+side*.203,1099.997+dy,height+.58,.063,.055,2.,WHITE)
            b(u+side*.04,1090.8,.149,.145,20.,.72,'slate')
            t((u+side*.17,1093.16,.22),(u+side*.17,1093.16,h),.079,'#aaa598')
        # Commercial bays below the residence, skirting the service entry.
        n=round((bound-left)/7.3)
        pitch=(bound-left)/n
        for j in range(n):
            cx=left+(j+.5)*pitch
            col=('#244c44','#465766','#a35b33','#833c36','#577984','#544439')[(j+2*wing)%6]
            b(cx,1100.832,.17,pitch-.59,.208,2.844,'#374651')
            b(cx,1100.968,.14,pitch-.542,.156,.369,FRAME)
            b(cx,1101.031,3.04,pitch-.161,.525,1.143,col)
            b(cx,1101.28,4.19,pitch-.081,.724,.119,'ivory')
            b(cx,1101.12,2.92,pitch-.16,.45,.091,'lamp')
            for k in range(6):
                b(cx+pitch*(k-2.5)/6,1100.98,.17,.071,.116,2.838,'#a0a2a0')
            for k in [-1,1]:
                b(cx+k*.56,1101.05,.956,.042,.071,.544,'metal')
            b(cx,1101.04,2.409,pitch-.548,.071,.089,'metal')
            b(cx,1101.14,.129,2.983,.72,.044,'stone')
            for k in range(4):
                b(cx+(k-1.5)*pitch/4,1100.894,4.34,pitch*.23,.219,.49,'#465159')
        for j in range(max(1,int(w/22))):
            u=x+(j-(int(w/22)-1)*.5)*19
            b(u,1080.601,.113,2.31,.196,3.14,FRAME)
            b(u,1080.478,.196,1.98,.076,2.94,'glass')
            b(u,1079.886,3.354,4.18,2.083,.181,'ivory')
            b(u,1080.407,.19,.063,.076,3.,'metal')

def cone(a,x,y,c):
    b=a.box;t=a.tube
    b(x,y,.103,.375,.371,.047,RUBBER)
    for j,(z,r,r2) in enumerate(((.15,.148,.116),(.324,.116,.094),(.445,.094,.068),(.59,.068,.049))):
        top=(.324,.445,.59,.69)[j]
        ring=[a.point(x+size*cos(i*pi/6),y+size*sin(i*pi/6),h)
              for size,h in ((r,z),(r2,top)) for i in range(12)]
        a.put(ring,[(i,i+12,(i+1)%12+12,(i+1)%12) for i in range(12)],c if j%2==0 else 'pearl')
    t((x,y,.685),(x,y,.745),.048,FRAME,10)

def fence(a,x0,x1,y):
    b=a.box
    for h in (.244,1.514):
        b((x0+x1)*.5,y,h,x1-x0,.115,.108,FRAME)
    for x in (x0,x1):
        b(x,y,.198,.128,.147,1.438,FRAME)
        a.tube((x,y-.078,.177),(x,y+.082,.177),.092,RUBBER,10)
    n=max(2,round((x1-x0)/.17))
    for i in range(1,n):
        b(x0+(x1-x0)*i/n,y,.343,.043,.057,1.174,FRAME)

def gate(a):
    b,t=a.box,a.tube
    # The booth and the lettering pier are on opposite sides of the opening.
    b(402.68,1091.37,.132,6.10,4.91,3.094,WHITE)
    b(402.68,1091.37,3.226,7.16,5.914,.54,'#d4d3cc')
    b(402.68,1091.37,3.766,7.19,5.94,.061,'#bcbcb7')
    b(402.68,1091.37,.132,6.17,4.993,.144,'#919696')
    for y in (1088.893,1093.853):
        b(404.011,y,1.188,2.754,.093,1.602,FRAME)
        b(404.011,y,1.23,2.662,.111,1.5,'#36434b')
        b(404.011,y,2.421,2.742,.126,.063,'metal')
        for u in (-1.286,.23,1.286):
            b(404.011+u,y,1.184,.052,.127,1.601,'metal')
        b(404.011,y,1.131,2.876,.246,.064,'#939799')
    b(405.795,1092.021,1.177,.169,3.033,1.625,'#31404a')
    b(405.86,1092.021,2.425,.067,3.031,.057,'metal')
    for j in (-1,0,1):b(405.9,1092.02+1.453*j,1.177,.052,.064,1.625,'metal')
    b(405.762,1089.624,.139,.139,1.12,2.617,FRAME)
    b(405.856,1089.625,.332,.084,.948,2.279,'#42505b')
    b(405.893,1089.308,1.015,.056,.051,.372,'ivory')
    b(405.882,1094.106,3.161,.266,.22,.094,'lamp')
    b(401.93,1093.977,.502,.869,.334,.557,'#c1c5b9')
    for k in range(5):b(401.931,1094.15,.589+k*.076,.721,.029,.029,'metal')
    # White asymmetric pier with a red calligraphic name.
    b(417.8,1090.45,.132,2.75,1.565,5.88,'#eceae2')
    b(417.8,1090.45,.132,2.86,1.694,1.064,FRAME)
    b(417.8,1090.45,6.012,3.532,2.08,.20,WHITE)
    b(417.8,1090.45,6.212,3.668,2.17,.084,'#b1b5ad')
    for k,ch in enumerate('石家庄学院'):
        letters(a,ch,417.89,1091.31,5.272-k*.79,.865,'#921522')
        letters(a,ch,417.8,1089.601,5.272-k*.79,.865,'#921522','N')
    for x in (416.504,419.095):
        b(x,1091.243,.13,.091,.117,5.88,WHITE)
    fence(a,397.13,399.62,1091.32)
    fence(a,419.21,423.95,1090.524)
    fence(a,405.95,407.86,1091.3)
    fence(a,412.95,414.67,1091.3)
    for x in (405.985,414.84,416.08):
        b(x,1091.266,.106,.32,.65,1.314,FRAME)
        b(x,1091.63,.536,.185,.053,.512,'#84999f')
        b(x,1091.639,1.236,.182,.049,.061,'#53d9a0')
    # Blue sunshade and an open pedestrian channel by the east pier.
    for x in (419.76,422.3):
        for y in (1091.81,1094.49):
            t((x,y,.134),(x,y,2.338),.024,'ivory')
    for s in (-1,1):
        b(421.03,1093.15+1.361*s,2.221,2.79,.044,.171,'signblue')
        b(421.03+1.352*s,1093.15,2.221,.045,2.79,.171,'signblue')
    a.put([a.point(421.03+i*1.401,1093.15+j*1.406,2.385) for i,j in ((-1,-1),(-1,1),(1,1),(1,-1))]+[a.point(421.03,1093.15,3.391)],
          [(i,(i+1)%4,4) for i in range(4)],'#274783')
    # Registration notices. Leave a free walking line through the centre.
    t((415.085,1093.42,.132),(415.085,1093.42,3.6),.045,'metal')
    b(415.085,1093.42,2.116,.87,.074,1.44,'pearl')
    b(415.085,1093.47,2.146,.814,.05,1.38,'#195598')
    for j,s in enumerate(('外来','车辆','登记')):
        letters(a,s,415.085,1093.52,3.257-j*.431,.354,'pearl')
    b(416.04,1097.73,.19,.995,.078,1.303,'ivory')
    b(416.04,1097.782,.226,.938,.044,1.22,'#984639')
    letters(a,'外\n来\n车\n辆',415.829,1097.829,.858,.236,WHITE)
    letters(a,'停\n车\n登\n记',416.246,1097.829,.858,.236,WHITE)
    for x in (415.57,416.51):
        b(x,1097.73,.137,.046,.062,1.367,'metal')
        t((x,1097.71,1.421),(x,1097.27,.136),.026,'metal')
    # Wheel stops and cones on the sidewalk, raised black/yellow speed hump.
    for j in range(30):
        b(405.895+j*.311,1097.853,.101,.31,.343,.048,YELLOW if j%2 else RUBBER)
    from real13 import gate_detail
    gate_detail(a)
    for i,x in enumerate((406.29,407.81,409.129,412.812,414.54)):
        cone(a,x,1098.28,('red','red',RUBBER,'#afe229','red')[i])
    for i in range(4):
        y=1102.36+i*2.71
        cone(a,405.44,y,'red' if i%2==0 else YELLOW)
        for x in (401.95,403.53):
            for side in (-1,1):t((x+.56*side,y,.13),(x+.56*side,y,.43),.037,YELLOW)
            t((x-.56,y,.43),(x+.56,y,.43),.037,YELLOW)
            t((x-.19,y,.43),(x+.19,y,.43),.04,RUBBER)
    for x in (401.76,402.96):
        for s in (-1,1):
            t((x+s*.231,1094.8,.134),(x-s*.231,1094.8,.912),.046,YELLOW)
    for i in range(6):b(401.86+i*.2,1094.8,.736,.2,.116,.128,YELLOW if i%2 else RUBBER)
    for i in range(4):
        x=419.17+i*1.22
        b(x,1099.03,.14,1.14,.53,.472,'stone')
        b(x,1099.03,.612,1.14,.297,.295,'stone')
    for x in (403.22,417.6):
        for i in range(3):
            y=1084-i*11.9
            t((x,y,.14),(x,y,5.364),.045,WHITE)
            s=1 if x<410 else -1
            t((x,y,5.093),(x+s*1.54,y,5.47),.032,WHITE)
            b(x+s*1.57,y,5.453,.523,.196,.063,'lamp')

def south_gate(a):
    # Keep the tree generator sequence stable north of the sports grounds.
    for x in (364,376,443,455,466):a.tree(x,1112,7.8,'plane')
    a.trees[:]=[p for p in a.trees if not (
        (325<a.cx+p[0]<688 and 1078<a.cy-p[1]<1125) or
        (400<a.cx+p[0]<421 and 1055<a.cy-p[1]<1094))]
    # Restore the pre-frontage random state once the pavement trees are planted.
    from base import R
    state=R.getstate()
    for x in (336,348,360,374,385,396,402,419,432,446,460,476,490,503,518,536,552,566,580,598,610,626,642,656,673):
        a.tree(x,1123,6.7+(x%5)*.51,'plane')
    R.setstate(state)
    residences(a)
    a.group('s_southgate','南门 · 学苑路',410.4,1091.3,4.6,'入口',
            '两栋红砖公寓间的南门。面向校园时，白色门岗和好想来在左手，竖排校名墙在右手。沿路向北可到停车场。',
            [408.87,1118.56,3.55,410.55,1091.3,3.04])
    b=a.box
    # Six metres of clear sidewalk along the row of shops on each side.
    for x0,x1 in ((326,405.84),(415,701)):
        x=(x0+x1)*.5
        b(x,1104.291,.002,x1-x0,7.418,.13,'gatewalk')
        b(x,1107.917,.132,x1-x0,.161,.008,'stone')
        b(x,1117.317,.001,x1-x0,18.613,.079,'#978f85')
        b(x,1123.781,.082,x1-x0,3.89,.028,'stone')
    for x0,x1 in ((397,405.84),(415,424)):
        b((x0+x1)*.5,1090.3,.001,x1-x0,20.56,.131,'gatewalk')
    b(410.42,1106.12,.064,9.16,40.8,.037,'gatepave')
    for x in (406.234,414.57):
        b(x,1108.938,.102,.089,34.26,.005,'#ede6d3')
    for i in range(6):
        b(410.437,1106.83+i*3.32,.104,.086,2.5,.006,'#c2a056')
    b(412.452,1104.79,.103,.235,2.071,.005,'pearl')
    a.poly([(411.819,1103.834),(412.452,1102.435),(413.085,1103.834)],.103,.006,'pearl')
    for j in range(9):
        b(410.42,1087.19+j*4.59,.103,9.148,.024,.004,'#746b62')
    for z in (1105.4,1111.1,1121.1):
        b(405.603,z,.134,.38,.682,.004,FRAME)
        for j in range(7):
            b(405.589,z-.264+.087*j,.138,.312,.039,.006,'metal')
    gate(a)
    scooters(a)
    # Parallel rows of perpendicular parking along the commercial strip.
    # Leave the gate, curb and path from the shop unobstructed.
    for x0,count in ((342,20),(425,23),(515,20),(605,22)):
        for i in range(count+1):
            b(x0+i*2.862,1116.01,.082,.081,5.376,.005,'#e0daca')
        b(x0+count*1.431,1118.663,.082,count*2.862,.076,.005,'#e0daca')
    for i,x in enumerate((346.3,363.45,380.64,383.52,394.95,426.45,429.27,432.15,
                          443.65,446.47,475.05,477.94,522.16,553.62,609.33,626.46)):
        car(a,x,1116.06,.089,'S' if i%4 else 'N',('sedan','hatch','suv')[i%3],(1,0,3,2,4,0,6,1)[i%8])
    # The crossing follows the mapped Xueyuan Road centreline in streets10.
    snack_shop(a)
