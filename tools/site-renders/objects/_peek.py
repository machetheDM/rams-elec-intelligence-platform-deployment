import importlib
def build(kit, obj="generator", parts="", apart="0"):
    r = importlib.import_module("objects." + obj).build(kit)
    keep = parts.split(",") if parts else None
    for c in r.children:
        if keep and c.name not in keep:
            for o in kit.descendants(c):
                o.hide_render = True
        c.location = [v * float(apart) for v in c["explode"]]
    return r
