"""Tiny writer for Godot 3 text scenes (.tscn) and resources (.tres)."""


class Raw:
    def __init__(self, s): self.s = s
    def __str__(self): return self.s


def V2(x, y): return Raw('Vector2( %s, %s )' % (fmt_num(x), fmt_num(y)))
def R2(x, y, w, h): return Raw('Rect2( %s, %s, %s, %s )' % tuple(fmt_num(v) for v in (x, y, w, h)))
def Col(r, g, b, a=1.0): return Raw('Color( %s, %s, %s, %s )' % tuple(fmt_num(v) for v in (r, g, b, a)))
def NP(p): return Raw('NodePath("%s")' % p)


def HexCol(h, a=1.0):
    h = h.lstrip('#')
    return Col(int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def fmt_num(v):
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        s = ('%.6f' % v).rstrip('0').rstrip('.')
        return s if s not in ('-0', '') else '0'
    return str(v)


def val(v):
    if isinstance(v, Raw):
        return str(v)
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, (int, float)):
        return fmt_num(v)
    if isinstance(v, str):
        return '"' + v.replace('\\', '\\\\').replace('"', '\\"') + '"'
    if isinstance(v, (list, tuple)):
        return '[ ' + ', '.join(val(x) for x in v) + ' ]'
    if isinstance(v, dict):
        return '{\n' + ',\n'.join('%s: %s' % (val(k), val(x)) for k, x in v.items()) + '\n}'
    if v is None:
        return 'null'
    raise TypeError(v)


class Scene:
    def __init__(self):
        self.ext = []      # (path, type)
        self.subs = []     # (type, props)
        self.nodes = []    # text
        self.conns = []

    def ext_res(self, path, typ):
        for i, (p, t) in enumerate(self.ext):
            if p == path:
                return Raw('ExtResource( %d )' % (i + 1))
        self.ext.append((path, typ))
        return Raw('ExtResource( %d )' % len(self.ext))

    def sub(self, typ, **props):
        self.subs.append((typ, props))
        return Raw('SubResource( %d )' % len(self.subs))

    def node(self, name, typ=None, parent=None, instance=None, groups=None, **props):
        h = '[node name="%s"' % name
        if typ:
            h += ' type="%s"' % typ
        if parent is not None:
            h += ' parent="%s"' % parent
        if instance is not None:
            h += ' instance=%s' % instance
        if groups:
            h += ' groups=[%s]' % ', '.join('"%s"' % g for g in groups)
        h += ']'
        lines = [h]
        for k, v in props.items():
            k = k.replace('__', '/')
            lines.append('%s = %s' % (k, val(v)))
        self.nodes.append('\n'.join(lines))
        return name

    def connect(self, signal, frm, to, method, binds=None):
        s = '[connection signal="%s" from="%s" to="%s" method="%s"' % (signal, frm, to, method)
        if binds:
            s += ' binds= %s' % val(binds)
        s += ']'
        self.conns.append(s)

    def text(self):
        out = ['[gd_scene load_steps=%d format=2]' % (1 + len(self.ext) + len(self.subs)), '']
        for i, (p, t) in enumerate(self.ext):
            out.append('[ext_resource path="%s" type="%s" id=%d]' % (p, t, i + 1))
        if self.ext:
            out.append('')
        for i, (t, props) in enumerate(self.subs):
            out.append('[sub_resource type="%s" id=%d]' % (t, i + 1))
            for k, v in props.items():
                k = k.replace('__', '/')
                out.append('%s = %s' % (k, val(v)))
            out.append('')
        for n in self.nodes:
            out.append(n)
            out.append('')
        out += self.conns
        return '\n'.join(out) + '\n'

    def save(self, path):
        with open(path, 'w') as f:
            f.write(self.text())


class Res:
    """Generic .tres writer."""
    def __init__(self, typ):
        self.typ = typ
        self.ext = []
        self.subs = []
        self.props = []

    def ext_res(self, path, typ):
        for i, (p, t) in enumerate(self.ext):
            if p == path:
                return Raw('ExtResource( %d )' % (i + 1))
        self.ext.append((path, typ))
        return Raw('ExtResource( %d )' % len(self.ext))

    def sub(self, typ, **props):
        self.subs.append((typ, props))
        return Raw('SubResource( %d )' % len(self.subs))

    def set(self, k, v):
        self.props.append((k, v))

    def save(self, path):
        out = ['[gd_resource type="%s" load_steps=%d format=2]' % (self.typ, 1 + len(self.ext) + len(self.subs)), '']
        for i, (p, t) in enumerate(self.ext):
            out.append('[ext_resource path="%s" type="%s" id=%d]' % (p, t, i + 1))
        if self.ext:
            out.append('')
        for i, (t, props) in enumerate(self.subs):
            out.append('[sub_resource type="%s" id=%d]' % (t, i + 1))
            for k, v in props.items():
                out.append('%s = %s' % (k.replace('__', '/'), val(v)))
            out.append('')
        out.append('[resource]')
        for k, v in self.props:
            out.append('%s = %s' % (k, val(v)))
        with open(path, 'w') as f:
            f.write('\n'.join(out) + '\n')
