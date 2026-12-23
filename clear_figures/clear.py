"""One rule for every chart in the book: say the finding in words above the picture, and say in one line how to read it."""
MA = '#7A0019'; GR = '#6b6b6b'; LG = '#bdbdbd'

def header(f, title, how=None):
    """Write the finding (bold) and how to read the chart (gray) above it. The canvas grows upward and the chart keeps its size."""
    w, h = f.get_size_inches(); nt = title.count('\n') + 1; nh = (how.count('\n') + 1) if how else 0
    add = .12 + .2 * nt + .165 * nh + .1; H = h + add; inv = f.transFigure.inverted()
    anchors = [inv.transform_bbox(lg.get_bbox_to_anchor()) for lg in f.legends]
    for ax in f.axes:
        p = ax.get_position(); ax.set_position([p.x0, p.y0 * h / H, p.width, p.height * h / H])
    for t in f.texts:
        x, y = t.get_position(); t.set_position((x, y * h / H))
    f.set_size_inches(w, H)
    for lg, bb in zip(f.legends, anchors): lg.set_bbox_to_anchor((bb.x0, bb.y0 * h / H, bb.width, bb.height * h / H), transform=f.transFigure)
    y = 1 - .09 / H; f.text(.012, y, title, fontsize=11, fontweight='bold', va='top', ha='left', linespacing=1.02)
    if how: f.text(.012, y - (.2 * nt + .03) / H, how, fontsize=9.2, color='#404040', va='top', ha='left', linespacing=1.02)
