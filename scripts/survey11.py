"""Geographic controls shared by the Blender model and independent checks.

Site plan XY is east/south in nominal ground metres. Keep the two historical
image frames so floor, indoor, avatar and UE coordinates stay compatible.
Inputs are WGS84, NEVER pass raw consumer-map GCJ-02/BD-09 points here.
"""
from functools import lru_cache
from math import cos, radians, degrees, hypot
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRAMES = {'s':(114.59355,38.01815,400.,600.), 'n':(114.59935,38.0345,310.,310.)}
OFFSETS = {'s':(-400.,-600.), 'n':(198.7,-2130.)}
RADIUS=6378137.
BORDERS={'s':158980200,'n':158980214}

@lru_cache(None)
def features(site):
    source=ROOT/'geo'/f'{site}-osm.geojson'
    return {f['properties']['osm_id']:f for f in json.loads(source.read_text('utf-8'))['features']}

def project(site,lon,lat):
    l,b,x,y=FRAMES[site]
    return (x+RADIUS*radians(lon-l)*cos(radians(b)),y-RADIUS*radians(lat-b))

def geographic(site,x,y):
    l,b,u,v=FRAMES[site]
    return (l+degrees((x-u)/RADIUS/cos(radians(b))),b-degrees((y-v)/RADIUS))

def plan(site,way):
    geo=features(site)[way]['geometry']
    ring=geo['coordinates']
    if geo['type']=='Polygon':
        assert len(ring)==1 and ring[0][0]==ring[0][-1]
        ring=ring[0][:-1]
    elif geo['type']=='Point':
        ring=[ring]
    elif geo['type']!='LineString':
        raise ValueError(geo['type'])
    return [project(site,*p) for p in ring]

def along(line,axis,value):
    """Find the intersection with x=value (axis 0) or y=value (axis 1)."""
    for p,q in zip(line,line[1:]):
        if min(p[axis],q[axis])<=value<=max(p[axis],q[axis]) and p[axis]!=q[axis]:
            t=(value-p[axis])/(q[axis]-p[axis])
            return tuple(a+t*(b-a) for a,b in zip(p,q))
    raise ValueError(f'Coordinate {value} is outside the source way')

def road(site,way,axis,start,end):
    line=plan(site,way)
    return along(line,axis,start),along(line,axis,end)

def perimeter(site):
    """Fence centrelines. Entrance openings & setbacks are model decisions.

    Map vertices encode a land-use polygon, not a cadastral survey. An OSM campus
    boundary can follow a curb or property line, not the physical wall.
    """
    p=plan(site,BORDERS[site])
    if site=='n':
        assert len(p)==8 and p[0][0]>400 and p[7][0]<100
        top=[p[7],p[0]]
        bottom=p[5:7]
        return [[along(top,0,232),*p[:6],along(bottom,0,224)],
                [along(bottom,0,211),*p[6:],along(top,0,187)]]
    assert len(p)==14 and p[4][0]>680 and p[5][1]>1100
    # The west campus drive and north planting sit inside the parcel. Leave
    # space for the roadbed, for the existing bus shelter and for shop fronts.
    top=[p[3],p[4]]
    def east(y):
        x,y=along(p[4:6],1,y)
        return x-10.5,y
    def west(y):
        x,y=along(p[6:8],1,y)
        return x-11.2,y
    return [[east(337),east(p[4][1]),along(top,0,367)],
            [along(top,0,334),p[3],p[2],p[1],p[0],p[13],p[12],
             (183.5,p[11][1]),(184.7,p[10][1]),(193,p[9][1]),(227,p[8][1]),
             (240.7,p[7][1]),west(1100),(336,1100)],
            [(682,1100),east(1100),east(929)],
            [east(905),east(409)],[(498,1082),(513,1082)]]

def reference_axes():
    """Road centreline anchors and paired carriageways, in plan coordinates."""
    n1,n2=road('n',151283354,0,43,608),road('n',473513821,0,43,608)
    return {
        's_zhufeng':road('s',151283390,1,43,1143.93),
        's_xueyuan':road('s',158260016,0,210,757),
        's_lijiang':road('s',158845605,0,716.36,877.9),
        'n_yuhua':tuple(((x+u)/2,(y+v)/2) for (x,y),(u,v) in zip(n1,n2)),
        'n_xiangjiang':road('n',151283366,0,42,609),
        'n_zhufeng':road('n',151283390,1,50,566),
        'n_tianshan':tuple(((x+u)/2,(y+v)/2) for (x,y),(u,v) in zip(
            road('n',701831353,1,42,553),road('n',701876197,1,42,553))),
    }

def chainage(segment,axis,value):
    return hypot(*(x-y for x,y in zip(along(segment,axis,value),segment[0])))
