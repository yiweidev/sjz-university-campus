"""Six south-campus residences. Local plan coordinates are metres, +v south.
Room types demonstrate two accounts of the campus. They are not a roster.
Keep the central paired flights, corridors and display rooms in the collision mesh.
"""
from base import R, palette

palette.update(resfloor='c7bdae',resrail='476464',reswall='efeade',resoak='bc8457',
               resglass='5b7385',resbrick='a35042',rescloth='b8d1d4',reslight='fff5ce',
               resjade='a0c8bf',resmetal='dae1dc',resdoor='38635f')
wall,trim,oak,steel,rail='reswall','resmetal','resoak','resmetal','resrail'
fh=3.23


def residence(a,x,y):
    # Preserve the generator stream used by the old 78 x 17 m block. Nothing
    # outside the residence footprint should shift when an interior changes.
    R.choices(range(3),k=(22+4)*12-2)
    a.group('s_res%d_%d'%(x,y),'学生公寓 · %d / %d'%(x,y))
    def b(u,v,z,w,d,h,c):
        a.box(x+u,y+v,z,w,d,h,c)
    # Ground floor, central foyer and an unobstructed path from the crosswalk.
    b(0,0,.014,78,17,.154,'resfloor')
    b(0,14.77,.011,3.87,12.54,.085,'walk')
    b(0,8.88,.087,4.8,1.01,.078,'granite')
    b(0,9.01,2.92,5.49,1.91,.17,rail)
    b(0,9.56,2.886,4.62,.147,.028,'reslight')
    b(0,8.558,3.258,4.31,.19,.784,'resdoor')
    a.text('学生公寓',x,y+8.671,3.64,.575,'pearl')
    for s in (-1,1):
        b(38.89*s,0,.15,.21,16.996,19.393,'resbrick')
        b(1.78*s,8.449,.162,.316,.41,2.751,trim)
        b(1.62*s,8.211,.178,.06,.925,2.536,'resglass')
        b(1.56*s,8.533,.932,.046,.048,.691,steel)
        for j in (-1,1):b(2.32*s,j*4.86,.17,.18,7.05,19.25,wall)
    # Clear 2.25 m cross-corridor. Only the two north sides of the foyer
    # have full-height partitions, leaving easy turns in the circulation area.
    for f in range(6):
        z=.168+fh*f
        def q(u,v,h,w,d,ht,c):b(u,v,z+h,w,d,ht,c)
        if f:
            for s in (-1,1):q(s*20.645,0,-.178,36.71,17,.178,'resfloor')
            q(0,3.56,-.178,4.58,9.88,.178,'resfloor')
            q(0,-7.235,-.178,4.58,2.53,.178,'resfloor')
        for s in (-1,1):
            q(0,s*8.563,2.893,78.115,.208,.176,trim)
            q(39.043*s,0,2.9,.139,17.21,.155,trim)
            # Centre bay, on the entrance facade the ground level stays open.
            if s==-1 or f:
                q(0,s*8.38,.0,4.72,.215,2.91,'resbrick')
                q(0,s*8.528,.69,3.447,.145,1.963,'resglass')
                q(0,s*8.611,.685,.072,.065,1.972,trim)
                q(0,s*8.617,2.095,3.488,.065,.073,trim)
            # Balconies are glazed. The four open bays have recessed clear
            # openings with a low parapet and real exterior sight lines.
            for wing in (-1,1):
                q(wing*22.903,s*8.376,0,32.0,.211,2.927,'resbrick')
                q(wing*22.903,s*8.549,.87,31.838,.18,1.789,'resglass')
                q(wing*22.903,s*8.665,2.118,31.96,.077,.069,trim)
                q(wing*22.903,s*8.591,.774,32.065,.381,.102,trim)
                for i in range(15):
                    u=wing*(7.044+i*2.261)
                    q(u,s*8.652,.807,.083,.112,1.894,steel)
                # A run of closed doors between the occupied bays.
                q(wing*22.87,s*1.309,0,32.06,.158,3.052,wall)
                q(wing*22.87,s*1.219,.04,32.08,.047,.842,'resjade')
                for i in range(7):
                    u=wing*(9.206+i*4.528)
                    q(u,s*1.193,.018,1.118,.112,2.25,'resdoor')
                    q(u,s*1.127,1.508,.544,.033,.397,'resglass')
                    q(u+.397,s*1.094,.95,.158,.075,.057,oak)
                # Four open bedrooms on each level. Each has a 1.24 m door.
                u=wing*4.57
                q(wing*6.831,s*4.852,0,.158,7.111,3.052,wall)
                q(u,s*8.385,0,4.55,.232,.837,'resbrick')
                q(u,s*8.385,2.592,4.55,.232,.465,'resbrick')
                for j in (-1,1):
                    q(u+j*2.053,s*8.385,.83,.43,.232,1.77,'resbrick')
                    q(u+j*.69,s*8.391,.836,.068,.111,1.762,trim)
                    q(u+j*1.416,s*1.304,0,1.563,.17,2.212,wall)
                    q(u+j*.673,s*1.291,0,.085,.217,2.248,rail)
                    q(u+j*1.472,s*1.186,.051,1.437,.051,.805,'resjade')
                q(u,s*1.304,2.211,4.48,.17,.845,wall)
                q(u,s*1.274,2.205,1.433,.24,.083,rail)
                q(u+.71,s*1.881,.012,.066,1.024,2.18,'resdoor')
                q(u,s*8.391,2.11,3.872,.111,.066,trim)
                q(u,s*8.224,.814,4.33,.48,.092,trim)
                q(u,s*4.34,2.941,.235,1.26,.079,'reslight')
                # Bed platforms and wardrobe ends are physical solids. Smaller
                # textiles, ladders, books and chairs are batched locally in JS.
                for j in (-1,1):
                    for k in (0,1):
                        v=2.84+2.176*k
                        loft=j==1 and k==0
                        if not loft:
                            q(u+j*1.614,s*v,.32,.976,2.029,.151,'rescloth')
                        if not loft or wing>0:
                            q(u+j*1.614,s*v,1.605,.976,2.029,.128,'rescloth')
                        if loft:q(u+1.694,s*v,.724,.726,1.924,.075,oak)
                        for r in (-1,1):
                            q(u+j*1.144,s*(v+r*.989),0,.044,.044,2.005,rail)
                    q(u+j*1.847,s*7.054,0,.623,1.84,.719,oak)
                    q(u+j*1.846,s*7.054,.718,.654,1.866,.061,'resmetal')
        # Stairwell opens straight off the lobby. Each tread rises 17.94 cm.
        q(0,0,2.873,1.64,.301,.048,'reslight')
        for wing in (-1,1):
            for k in range(4):
                q(wing*(6.21+8.59*k),0,2.936,1.627,.239,.065,'reslight')
        if f<5:
            step=fh/18
            for i in range(9):
                q(-1.145,-1.548-i*.311,i*step,2.174,.312,step,'resfloor')
                q(1.145,-4.036+i*.311,(9+i)*step,2.174,.312,step,'resfloor')
            q(0,-5.075,fh*.5-.153,4.571,1.78,.153,'resfloor')
            for s in (-1,1):
                start=0 if s==-1 else 1
                a.tube((x+s*.106,y-1.4,z+.93+start*fh),(x+s*.106,y-4.184,z+fh*.5+.93),.042,rail)
                for j in (0,4,8):
                    q(s*.106,-1.55-j*.311,(j+1 if s==-1 else 18-j)*step,.043,.043,.94,rail)
        q(0,-6.057,0,4.52,.144,3.055,wall)
        if not f:
            q(1.844,5.177,0,.78,2.804,.976,'resdoor')
            q(1.844,5.177,.976,.827,2.854,.073,oak)
            q(-2.187,4.127,.898,.162,2.76,1.114,rail)
            q(-2.084,4.26,1.03,.053,2.26,.859,'resjade')
    top=.168+6*fh
    b(0,0,top-.166,78.44,17.35,.318,trim)
    b(0,0,top+.152,77.78,16.8,.076,'roof')
    for s in (-1,1):
        for k in range(17):
            b(s*(2.84+2.087*k),4.49,top+.238,1.97,3.36,.186,'#403f49')
            b(s*(2.84+2.087*k),2.996,top+.43,1.911,.34,.27,steel)
    b(0,-3.11,top+.21,5.062,6.141,1.86,'resbrick')
    b(0,-3.11,top+2.07,5.34,6.424,.221,trim)
