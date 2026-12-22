"""Build the web and UE5 editions from both official local GLBs, with rollback."""
from pathlib import Path
from datetime import datetime
import os, subprocess as sp, sys, shutil, json, argparse
BASE=Path(__file__).resolve().parents[1]
GAME=BASE/'UE5/CampusWalk'
DATA=GAME/'Content/CampusData'
def run(*args):
    print('>',*[str(a) for a in args],flush=True)
    sp.run([str(a) for a in args],cwd=BASE,check=True)
def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--downloads',type=Path,default=Path.home()/'Downloads')
    cli.add_argument('--blender',type=Path,default=Path(os.environ.get('LOCALAPPDATA',''))/'Programs/blender-5.2.6-windows-x64/blender.exe')
    args=cli.parse_args()
    if not args.blender.is_file():raise FileNotFoundError(args.blender)
    exe=sys.executable
    status=sp.run([exe,'scripts/stage_selected.py','--apply','--downloads',str(args.downloads)],cwd=BASE)
    if status.returncode:
        print('Both matching GLB downloads are needed. No changes to the game.')
        return status.returncode
    run(args.blender,'-b','-t','4','--factory-startup','--python-exit-code','1','-P','scripts/rig_selected.py')
    run(exe,'scripts/selected_to_ue.py')
    models=json.loads((BASE/'data/selected.json').read_text(encoding='utf8'))
    credits='\n\n'.join(m['title']+' by '+m['author']+'\n'+m['url']+'\nCC BY 4.0 '+m['license'] for m in models)
    credits+='\n\nThe campus edition adapts axes, scale, armature, skin weights, motion and textures. Girl 5 also has a lengthened pleated skirt and adjusted fabric drape.\n'
    backup=BASE/'qa'/('pair-backup-'+datetime.now().strftime('%Y%m%d-%H%M%S'))
    outputs=[BASE/'index.html',BASE/'dist/石院漫游-双人设试玩.html',BASE/'dist/石院漫游-角色试衣间.html',DATA/'Characters.txt']
    outputs.extend(DATA/(key+ext) for key in ('girl','boy') for ext in ('.skin','.bin','.png'))
    for f in outputs:
        if f.exists():
            dest=backup/f.relative_to(BASE)
            dest.parent.mkdir(exist_ok=True,parents=True)
            shutil.copy2(f,dest)
    try:
        run('node','scripts/atelier.cjs','--selected')
        run('node','scripts/build.cjs','--selected')
        run(exe,'scripts/selected_to_ue.py','--apply')
        run(exe,GAME/'verify_data.py')
        for f in [DATA/'Characters.txt',BASE/'dist/Selected/Characters.txt']:f.write_text(credits,'utf8')
        run(exe,'qa/looks.py')
        run(exe,'qa/play.py')
        run(exe,'qa/touch-play.py')
    except BaseException:
        for f in outputs:
            old=backup/f.relative_to(BASE)
            if old.is_file():shutil.copy2(old,f)
            elif f.is_file():f.unlink()
        print('Restored previous game files')
        raise
    print('Web and UE data updated. Review faces and animation before publication. Backup:',backup)
    return 0
if __name__=='__main__':sys.exit(main())
