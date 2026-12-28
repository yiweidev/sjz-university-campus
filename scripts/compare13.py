"""Build a private, offline photo-to-game viewer from local references.

Do not distribute the output. Local reference paths are never written to Git.
Only the private copy embeds the player's temporary photos and game frames.
"""
import argparse, base64, json, math, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'qa'))
from real13 import SHOTS as ALL_SHOTS
SHOTS=dict(list(ALL_SHOTS.items())[:14])
from controls13 import run
from atlas11 import outlines, read_model
QA=ROOT/'WalkV2/qa/real13'
HQ='https://hq.sjzc.edu.cn/columns/d6cf19c3-30db-479e-b9f1-4c8c98f68a34/202509/17/aa9af01b-769b-4d31-aebc-d9ad0f4d5e7c.html'
IT='https://www.sjzc.edu.cn/wlxxjsxy/columns/e13aef37-104c-4752-be61-3f8e2899bd4e/202607/16/22b73c9f-be01-4356-b106-659bea2570e9.html'
GROUPS=[
 ('ring','室内','环形绿植灯下','校方实拍 · 南区食堂','环形灯带、内圈吊植、两侧格架与居中大屏。绿色卡座在两侧。','游戏安排在第一食堂一层。报道没有标明这张照片的楼层，大屏画面为原创图形。'),
 ('sky','室内','天幕下的餐桌','校方实拍 · 南区食堂','沿中央过道看蓝天灯箱、飞鸟、黑色格栅和黄灰分色的独立餐椅。','游戏安排在第一食堂二层。层位和餐台、座位数量待核。'),
 ('sx352','室内','尚学楼 352 会议室','校方活动实拍','对齐长桌中轴、两侧深红墙板、浅木背景墙、吊顶灯带和右侧立柜。','实景为会议期间。游戏保留空场，墙面尺寸和座席间距按照片推定。'),
 ('gate','南门','进校方向的南门','现场照片 · 白天','面向校园，白色岗亭在左，校名墙在右。看登记牌、横向减速带、五个锥桶和地面箭头。','手机竖图与游戏横图视野不同。卷门滑动和通行宽度兼顾骑行。'),
 ('night','南门','夜色里的岗亭','现场照片 · 夜晚','从西侧人行道望向校内，核对门楣灯、锥桶、防撞杆和深蓝色遮阳棚。','夜景照度为观感调校，未做照度测量。'),
 ('shop','南门','好想来与沿街公寓','现场照片 · 底商','出南门向右，门头包住转角。检查连续窗带、室外机、红色招牌和门前的电动车。','原照带文字遮挡。店内进门右侧收银、后墙冷柜与四列货架仅按品牌资料推定。'),
 ('east','南区','东门校名石','校园影像 · 学校正门','从东向西核对三支旗杆、校名石、广场中轴和远处的图书馆。','旗帜随时间摆动，照片与游戏季节有差异。'),
 ('sx','南区','尚学楼的挑檐','校园影像 · 尚学楼','从广场向南看。红砖端楼在左、弧形门厅居中，远端蓝色挑墙在右。','校名高度与树冠按照片相互遮挡的关系调整。窗格与柱间距仍是估算。'),
 ('sz','南区','尚知楼的圆厅','校园影像 · 尚知楼','从广场向北看。红砖端楼在右，蓝色挑墙在左，观察圆形天窗与侧向窗带。','尚知与尚学方位相对，挑墙开洞不同。檐口厚度未经测量。'),
 ('admin','南区','行政楼门架','校园影像 · 行政楼','观察灰白色门架与红砖楼翼、竖向玻璃带、连通天桥的比例。','绿植和入口前的铺装范围为推定。'),
 ('n-hall','北区','综合教学楼与拱门','校园影像 · 北区综合教学楼','对齐弧形组团、拱门中心、楼名金字和前景花木。','照片与游戏的拍照距离不同，现状树高和空调位置尚未测量。'),
 ('n-lib','北区','北区图书馆门厅','校园影像 · 北区图书馆','对照中央竖向玻璃带、两端浅色圆柱、砖红色门架及两侧窗带。','北图组团的图上屋面外框中心差约 5.5 米，保留已有步行入口，等待地面参照。'),
 ('hall','南区','体育馆东侧长翼','屋面核对 · 南区','橙线为新 GLB 中四米以上的投影。南端超出主馆，长翼紧邻主馆东边。','这里核对的是俯视轮廓，没有对应地面实拍。高度、层数、功能、门窗均为推定。'),
 ('n-wing','北区','田径场西侧内翼','屋面核对 · 北区','南北两座场馆之间补上内翼屋面及分段屋顶，检查与原西翼、田径场的关系。','这里核对的是俯视轮廓，没有对应地面实拍。玻璃分格和使用功能待核。')]
REF={'east':0,'sx':1,'n-hall':2,'n-lib':4,'admin':8,'sz':14}

def dataurl(p):
    return 'data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode('ascii')

def build(args):
    reports=run()
    model=read_model(ROOT/'model/campus.glb')
    photos=ROOT/'references'
    sources=photos/'sources.json'
    catalog=json.loads(sources.read_text('utf8')) if sources.exists() else {}
    shots=[]
    coords=[json.loads((QA/f/'cameras.json').read_text('utf8')) for f in ('before','after')]
    assert set(coords[0])==set(coords[1])==set(SHOTS)=={s[0] for s in GROUPS}
    order=list(SHOTS)
    for key,group,title,source,look,uncertain in sorted(GROUPS,key=lambda row:order.index(row[0])):
        ref=None;url=None;crop=None
        if key in ('ring','sky','sx352'):
            ref=QA/'ref'/('canteen4.jpg' if key=='ring' else 'canteen8.jpg')
            if key=='sx352':ref=QA.parent/'floors12/ref/sx352.jpg'
            url=IT if key=='sx352' else HQ
        elif key in REF:
            ref=next(photos.glob(f'参考{REF[key]:02d}_*.jpg'),None)
            if ref:url=catalog.get(ref.name,[None])[0]
        elif key in ('hall','n-wing'):
            s=key=='hall';ref=ROOT/'logs'/('south.jpg' if s else 'north.jpg')
            uid='s_sportwing13' if s else 'n_sportwing13'
            w,h=(800,1200) if s else (620,620)
            crop=dict(rect='550 565 179 139' if s else '304 225 179 139',w=w,h=h,
                      paths=outlines(model,uid,(w,h)),gap=reports[0 if s else 1]['centre'])
        else:
            ref=getattr(args,key)
        x,y,X,Y,z,pitch,fov=SHOTS[key]
        assert math.dist(*[d[key] for d in coords])<.06,(key,'different camera positions')
        shots.append(dict(key=key,group=group,title=title,source=source,look=look,note=uncertain,
                          ref=(dataurl(ref) if key in ('shop','night','gate') else ref.resolve().as_uri())
                              if ref and ref.is_file() else None,url=url,crop=crop,
                          plan=[x,y],bearing=round(math.degrees(math.atan2(X-x,y-Y))%360,1),
                          tilt=round(-math.degrees(pitch),1),fov=fov,
                          old=dataurl(QA/'before'/(key+'.jpg')),new=dataurl(QA/'after'/(key+'.jpg'))))
    dest=ROOT/'dist/石院漫游-1.3-实景对照.html'
    dest.parent.mkdir(exist_ok=True)
    data=json.dumps(dict(shots=shots,ledger=reports),ensure_ascii=False,separators=(',',':'))
    template=(ROOT/'scripts/compare13.html').read_text('utf8')
    dest.write_text(template.replace('/*DATA*/',data.replace('</','<\\/')),'utf8')
    print(dest, len(shots),'views;',sum(bool(s['ref']) for s in shots),'local reference files')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('gate','night','shop'):parser.add_argument('--'+key,type=Path)
    build(parser.parse_args())
