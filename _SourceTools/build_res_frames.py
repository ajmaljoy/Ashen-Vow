from tscn import *

def frames_res(out, anims):
    """anims: list of (name, sheet_path, fw, fh, frame_list, fps, loop)"""
    r = Res('SpriteFrames')
    alist = []
    for (name, sheet, fw, fh, fl, fps, loop) in anims:
        tex = r.ext_res(sheet, 'Texture')
        fr = []
        for i in fl:
            fr.append(r.sub('AtlasTexture', atlas=tex, region=R2(i * fw, 0, fw, fh)))
        alist.append({'frames': fr, 'loop': loop, 'name': name, 'speed': float(fps)})
    r.set('animations', alist)
    r.save(out)

