"""The shared core of the hull bridge trees (gen_prefix_hulls.py and gen_arith_hulls.py): a pow2 seg tree over the points
(i, val[i]), i < m, where each internal node stores only the bridge of its upper hull (the hull edge from a point in its
left child to one in its right child, found in O(level) by walking both children down at once, as in Overmars and van
Leeuwen) and a tag "index i gains base + step * i". Adding a progression to a whole node tilts all its points together,
so its hull and its bridge stay put: only the O(log N) nodes an update cuts get a new bridge, O(log^2 N) per update. A
max walks down one root-to-leaf path following the bridges' slopes. Tags are never pushed down: a node's bridge values
count its own tag but not its ancestors', and every walk adds up the tags it passes. Sides: 1 keeps the upper hull of
the values (max), -1 the upper hull of their negatives (min); both read the same values and tags.

The class using it sets self.m (the point count) and calls self._build(points) from its constructor; its sides line
carries the variant markers (see SIDES_PY / SIDES_CPP).
"""

SIDES_PY = '''\
        self.sides = [self._side(1), self._side(-1)]  # (sign, p, q, vp, vq): the max side, then the min side  # @b
        self.sides = [self._side(1)]  # (sign, p, q, vp, vq) of the max side  # @xo
        self.sides = [self._side(-1)]  # (sign, p, q, vp, vq) of the min side  # @no'''

CORE_PY = '''
    def _side(self, sg):  # an empty side: per internal node, the bridge from point p to point q and their values
        size = self.size
        return (sg, [0] * size, [0] * size, [0] * size, [0] * size)

    def _build(self, pts):  # the tree over the points (i, pts[i]), O(m)
        m = self.m
        size, log = 1, 0
        while size < m:
            size *= 2
            log += 1
        self.size, self.log = size, log
        self.val = pts  # val[i]: point i's value, not counting its ancestors' tags
        self.base = [0] * size  # an internal node's tag: every index i below it gains base + step * i
        self.step = [0] * size

    def _bridges(self):  # every bridge, bottom up, O(m)
        size, m = self.size, self.m
        for s in range(1, self.log + 1):
            for x in range(size >> s, size >> (s - 1)):
                if ((2 * x + 1) << (s - 1)) - size < m:  # (a node with nothing on its right is just its left child)
                    self._pull(x, s)

    def _apply(self, t, B, S):  # every index i under node t gains B + S * i
        if t >= self.size:
            i = t - self.size
            self.val[i] += B + S * i
            return
        self.base[t] += B
        self.step[t] += S
        for sg, p, q, vp, vq in self.sides:
            vp[t] += sg * (B + S * p[t])
            vq[t] += sg * (B + S * q[t])

    def _pull(self, x, s):  # node x's bridges (x at level s has points on both sides), O(s)
        size, m, val, base, step = self.size, self.m, self.val, self.base, self.step
        mid = ((2 * x + 1) << (s - 1)) - size  # the first index in the right child
        for sg, p, q, vp, vq in self.sides:
            # one cursor in each child, each with the tags it passed on the way down; each step rules out part of one
            # cursor's hull and moves that cursor down a level, until both are single points: the bridge's ends
            a, aB, aS = 2 * x, 0, 0
            b, sb, bB, bS = 2 * x + 1, s - 1, 0, 0
            while True:
                while b < size and ((2 * b + 1) << (sb - 1)) - size >= m:  # nothing on b's right: b is its left child
                    bB += base[b]
                    bS += step[b]
                    b, sb = 2 * b, sb - 1
                if a >= size and b >= size:
                    break
                if a >= size:  # a's bridge (p1, y1) -> (p2, y2), on this side (a single point: itself twice)
                    p1 = p2 = a - size
                    y1 = y2 = sg * (val[p1] + aB + aS * p1)
                else:
                    p1, p2 = p[a], q[a]
                    y1, y2 = vp[a] + sg * (aB + aS * p1), vq[a] + sg * (aB + aS * p2)
                if b >= size:  # b's bridge (p3, y3) -> (p4, y4)
                    p3 = p4 = b - size
                    y3 = y4 = sg * (val[p3] + bB + bS * p3)
                else:
                    p3, p4 = p[b], q[b]
                    y3, y4 = vp[b] + sg * (bB + bS * p3), vq[b] + sg * (bB + bS * p4)
                gapX, gapY = p3 - p2, y3 - y2
                goA = goB = -1  # which child a cursor moves to: 0 left, 1 right, -1 stays
                if a < size:
                    dx1, dy1 = p2 - p1, y2 - y1
                    if gapY * dx1 >= dy1 * gapX:  # point 3 is on or above a's bridge line
                        goA = 0
                if goA == -1 and b < size:
                    dx2, dy2 = p4 - p3, y4 - y3
                    if gapY * dx2 <= dy2 * gapX:  # point 2 is on or above b's bridge line
                        goB = 1
                if goA == -1 and goB == -1:
                    if b >= size:
                        goA = 1
                    elif a >= size:
                        goB = 0
                    elif (y2 * dx1 + dy1 * (mid - p2)) * dx2 > (y3 * dx2 - dy2 * (p3 - mid)) * dx1:  # (bridge lines at mid)
                        goA = 1
                    else:
                        goB = 0
                if goA != -1:
                    aB += base[a]
                    aS += step[a]
                    a = 2 * a + goA
                else:
                    bB += base[b]
                    bS += step[b]
                    b, sb = 2 * b + goB, sb - 1
            i, j = a - size, b - size
            p[x], q[x] = i, j
            vp[x] = sg * (val[i] + aB + aS * i + base[x] + step[x] * i)
            vq[x] = sg * (val[j] + bB + bS * j + base[x] + step[x] * j)

    def _update(self, x, s, l, r, B, S):  # every index i in l..r gains B + S * i
        st = (x << s) - self.size
        en = min(st + (1 << s) - 1, self.m - 1)
        if r < st or en < l:
            return
        if l <= st and en <= r:
            self._apply(x, B, S)
            return
        self._update(2 * x, s - 1, l, r, B, S)
        self._update(2 * x + 1, s - 1, l, r, B, S)
        if ((2 * x + 1) << (s - 1)) - self.size < self.m:
            self._pull(x, s)

    def _walk(self, t, s, aB, aS, side):  # the best value under node t (tags aB, aS above it), following the bridges
        sg, p, q, vp, vq = side
        size, m, base, step = self.size, self.m, self.base, self.step
        while t < size:
            if ((2 * t + 1) << (s - 1)) - size >= m:
                go = 0
            else:  # a rising bridge: the best is on the right
                go = 1 if vq[t] - vp[t] + sg * aS * (q[t] - p[t]) > 0 else 0
            aB += base[t]
            aS += step[t]
            t, s = 2 * t + go, s - 1
        i = t - size
        return self.val[i] + aB + aS * i

    def _query(self, x, s, l, r, aB, aS, side):  # the best value over l..r (max side: max, min side: min)
        st = (x << s) - self.size
        en = min(st + (1 << s) - 1, self.m - 1)
        if r < st or en < l:
            return None
        if l <= st and en <= r:
            return self._walk(x, s, aB, aS, side)
        aB += self.base[x]
        aS += self.step[x]
        u = self._query(2 * x, s - 1, l, r, aB, aS, side)
        v = self._query(2 * x + 1, s - 1, l, r, aB, aS, side)
        if u is None or v is None:
            return v if u is None else u
        return (u if u > v else v) if side[0] > 0 else (u if u < v else v)

    def _get(self, i):  # point i's value now
        base, step = self.base, self.step
        B = S = 0
        x = (i + self.size) >> 1
        while x:
            B += base[x]
            S += step[x]
            x >>= 1
        return self.val[i] + B + S * i

    def _values(self):  # every point's value now, O(m)
        out = self.val[:]
        size, m, base, step = self.size, self.m, self.base, self.step

        def walk(x, s, B, S):
            st = (x << s) - size
            if st >= m:
                return
            if x >= size:
                out[st] += B + S * st
                return
            walk(2 * x, s - 1, B + base[x], S + step[x])
            walk(2 * x + 1, s - 1, B + base[x], S + step[x])

        if m:
            walk(1, self.log, 0, 0)
        return out
'''

SIDES_CPP = '''\
        for (int sg : {1, -1}) sides.push_back(Side(sg, size));  // the max side, then the min side  // @b
        sides.push_back(Side(1, size));  // the max side  // @xo
        sides.push_back(Side(-1, size));  // the min side  // @no'''

MEMBERS_CPP = '''\
    using W = __int128;  // (hull tests multiply a value by two index gaps)
    int m, size = 1, lg = 0;  // the tree holds the points (i, val[i]) for i < m; size = the power of two at or above m
    vector<S> val;  // val[i]: point i's value, not counting its ancestors' tags
    vector<S> base, step;  // an internal node's tag: every index i below it gains base + step * i
    struct Side {
        int sg;  // 1: the upper hull of the values (max); -1: the upper hull of their negatives (min)
        vector<int> p, q;  // an internal node's bridge: the hull edge from point p (left child) to point q (right child)
        vector<S> vp, vq;  // the bridge ends' values on this side, counting the node's own tag but not its ancestors'
        Side(int sg_, int size) : sg(sg_), p(size), q(size), vp(size), vq(size) {}
    };
    vector<Side> sides;  // max side first, min side last'''

CORE_CPP = '''
    // the tree over the points (i, pts[i]) (m = pts.size()), O(m)
    void build(vector<S> pts) {
        m = (int)pts.size();
        while (size < m) size *= 2, lg++;
        val = move(pts);
        base.assign(size, 0), step.assign(size, 0);
    }

    // every bridge, bottom up, O(m)
    void bridges() {
        for (int s = 1; s <= lg; s++)
            for (int x = size >> s; x < size >> (s - 1); x++)
                if (!rightEmpty(x, s)) pull(x, s);  // (a node with nothing on its right is just its left child)
    }

    bool rightEmpty(int x, int s) const { return ((2 * x + 1) << (s - 1)) - size >= m; }  // node x at level s >= 1

    // every index i under node t gains B + St * i
    void apply(int t, S B, S St) {
        if (t >= size) {
            val[t - size] += B + St * (t - size);
            return;
        }
        base[t] += B, step[t] += St;
        for (Side& sd : sides) sd.vp[t] += sd.sg * (B + St * sd.p[t]), sd.vq[t] += sd.sg * (B + St * sd.q[t]);
    }

    // node t's bridge on side sd, with the tags tB, tS passed above it: (p1, y1) -> (p2, y2) (a leaf: itself twice)
    void ends(const Side& sd, int t, S tB, S tS, S& p1, W& y1, S& p2, W& y2) const {
        if (t >= size) {
            p1 = p2 = t - size;
            y1 = y2 = (W)sd.sg * (val[t - size] + tB + tS * p1);
            return;
        }
        p1 = sd.p[t], p2 = sd.q[t];
        y1 = sd.vp[t] + (W)sd.sg * (tB + tS * p1), y2 = sd.vq[t] + (W)sd.sg * (tB + tS * p2);
    }

    // node x's bridges (x at level s has points on both sides), O(s)
    void pull(int x, int s) {
        W mid = ((2 * x + 1) << (s - 1)) - size;  // the first index in the right child
        for (Side& sd : sides) {
            // one cursor in each child, each with the tags it passed on the way down; each step rules out part of one
            // cursor's hull and moves that cursor down a level, until both are single points: the bridge's ends
            int a = 2 * x, b = 2 * x + 1, sb = s - 1;
            S aB = 0, aS = 0, bB = 0, bS = 0;
            while (true) {
                while (b < size && rightEmpty(b, sb)) bB += base[b], bS += step[b], b *= 2, sb--;  // b is its left child
                if (a >= size && b >= size) break;
                S p1, p2, p3, p4;
                W y1, y2, y3, y4;
                ends(sd, a, aB, aS, p1, y1, p2, y2);
                ends(sd, b, bB, bS, p3, y3, p4, y4);
                W gapX = p3 - p2, gapY = y3 - y2, dx1 = p2 - p1, dy1 = y2 - y1, dx2 = p4 - p3, dy2 = y4 - y3;
                int goA = -1, goB = -1;  // which child a cursor moves to: 0 left, 1 right, -1 stays
                if (a < size && gapY * dx1 >= dy1 * gapX) goA = 0;  // point 3 is on or above a's bridge line
                if (goA == -1 && b < size && gapY * dx2 <= dy2 * gapX) goB = 1;  // point 2 is on or above b's
                if (goA == -1 && goB == -1) {
                    if (b >= size) goA = 1;
                    else if (a >= size) goB = 0;
                    else if ((y2 * dx1 + dy1 * (mid - p2)) * dx2 > (y3 * dx2 - dy2 * (p3 - mid)) * dx1) goA = 1;  // (at mid)
                    else goB = 0;
                }
                if (goA != -1) aB += base[a], aS += step[a], a = 2 * a + goA;
                else bB += base[b], bS += step[b], b = 2 * b + goB, sb--;
            }
            int i = a - size, j = b - size;
            sd.p[x] = i, sd.q[x] = j;
            sd.vp[x] = sd.sg * (val[i] + aB + aS * i + base[x] + step[x] * i);
            sd.vq[x] = sd.sg * (val[j] + bB + bS * j + base[x] + step[x] * j);
        }
    }

    // every index i in l..r gains B + St * i
    void update(int x, int s, int l, int r, S B, S St) {
        int st = (x << s) - size, en = min(st + (1 << s) - 1, m - 1);
        if (r < st || en < l) return;
        if (l <= st && en <= r) return apply(x, B, St);
        update(2 * x, s - 1, l, r, B, St), update(2 * x + 1, s - 1, l, r, B, St);
        if (!rightEmpty(x, s)) pull(x, s);
    }

    // the best value under node t (tags aB, aS above it), following the bridges
    S walk(const Side& sd, int t, int s, S aB, S aS) const {
        while (t < size) {
            bool right = !rightEmpty(t, s) && sd.vq[t] - sd.vp[t] + (W)sd.sg * aS * (sd.q[t] - sd.p[t]) > 0;  // rising
            aB += base[t], aS += step[t], t = 2 * t + right, s--;
        }
        return val[t - size] + aB + aS * (t - size);
    }

    // the best value over l..r (max side: max, min side: min), folded into res
    void query(const Side& sd, int x, int s, int l, int r, S aB, S aS, bool& any, S& res) const {
        int st = (x << s) - size, en = min(st + (1 << s) - 1, m - 1);
        if (r < st || en < l) return;
        if (l <= st && en <= r) {
            S v = walk(sd, x, s, aB, aS);
            if (!any || (sd.sg > 0 ? v > res : v < res)) res = v, any = true;
            return;
        }
        query(sd, 2 * x, s - 1, l, r, aB + base[x], aS + step[x], any, res);
        query(sd, 2 * x + 1, s - 1, l, r, aB + base[x], aS + step[x], any, res);
    }

    S best(const Side& sd, int l, int r) const {
        bool any = false;
        S res = 0;
        query(sd, 1, lg, l, r, 0, 0, any, res);
        return res;
    }

    // point i's value now
    S get(int i) const {
        S B = 0, St = 0;
        for (int x = (i + size) >> 1; x; x >>= 1) B += base[x], St += step[x];
        return val[i] + B + St * i;
    }

    // every point's value now, O(m)
    void values(int x, int s, S B, S St, vector<S>& out) const {
        int st = (x << s) - size;
        if (st >= m) return;
        if (x >= size) {
            out[st] = val[st] + B + St * st;
            return;
        }
        values(2 * x, s - 1, B + base[x], St + step[x], out), values(2 * x + 1, s - 1, B + base[x], St + step[x], out);
    }
'''
