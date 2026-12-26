"""Define the same game locations in Three.js metres and Unreal centimetres."""
import math, json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
spots=[
 ('s_gate','East Gate',664,377,686,377,'寻找旗杆前的校名石'),
 ('s_plaza','Central Walk',442,365,475,365,'穿过林荫道，找到广场花池'),
 ('s_learn','Shangzhi Hall',512,314,512,327,'靠近尚知楼的弧形门厅'),
 ('s_study','Shangxue Hall',512,441,512,428,'寻找尚学楼的雨棚'),
 ('s_lib','South Library',274,383,307,383,'登上四段石阶，从中央玻璃门进入二层'),
 ('s_sport','Running Track',305,795,305,827,'沿蓝色看台前的弯道出发'),
 ('n_gate','North Gate',208,96,208,74,'走进北区入口'),
 ('n_lib','North Library',211,175,211,157,'寻找图书馆的赭色门廊'),
 ('n_court','Garden',213,266,213,290,'靠近庭院中心的雕塑'),
 ('n_hall','Lecture Hall',214,306,214,279,'仰望半圆形拱架'),
 ('n_sport','North Track',415,296,424,327,'在跑道西侧留下足迹'),
 ('n_life','Dormitory Lane',216,466,216,434,'沿生活区小路抵达终点')]
target=root/'UE5/CampusWalk/Content/CampusData'
target.mkdir(parents=True,exist_ok=True)
web=[]; ue=[]
for id,en,x,y,x0,y0,hint in spots:
    cx,cy=(400,600) if id[0]=='s' else (-198.7,2130)
    yaw=math.atan2(x-x0,y0-y)
    web.append(dict(id=id, x=round(x-cx,3), z=y-cy, sx=round(x0-cx,3), sz=y0-cy, yaw=yaw,hint=hint))
    ue.append(f'{id[0]},{en},{(cy-y)*100:.0f},{(x-cx)*100:.0f},{(cy-y0)*100:.0f},{(x0-cx)*100:.0f},{math.degrees(yaw):.4f}')
(target/'stops.csv').write_text('\n'.join(ue)+'\n',encoding='ascii',newline='\n')
(root/'data/stops.json').write_text(json.dumps(web,ensure_ascii=False,indent=1),encoding='utf8')
