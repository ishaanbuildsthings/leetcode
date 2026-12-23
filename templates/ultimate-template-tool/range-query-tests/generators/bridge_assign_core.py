"""The hull bridge tree of bridge_core.py with one more update, rangeAssign, for gen_arith_hulls.py. An assigned node's
values all lie on one line (its tag base + step * i, ancestors' tags added on top), so its hull is just its two end
points: walks and queries stop there, and the bridge walk (pull) treats it as a two-point set whose "children" are its
ends. The nodes below an assigned node are out of date until an update cuts it; that update first pushes the line down
one level (each child becomes assigned to the line 0 + 0 * i under the parent's tag, which stays). Still O(log^2 N) per
update and range query. Same layout and side conventions as bridge_core.py, plus a flag per internal node.
"""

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
        self.base = [0] * size  # an internal node's tag: every index i below it gains base + step * i ...
        self.step = [0] * size
        self.asg = [False] * size  # ... or, if asg: every index i below it IS base + step * i (the nodes below are stale)

    def _bridges(self):  # every bridge, bottom up, O(m)
        size, m = self.size, self.m
        for s in range(1, self.log + 1):
            for x in range(size >> s, size >> (s - 1)):
                if ((2 * x + 1) << (s - 1)) - size < m:  # (a node with nothing on its right is just its left child)
                    self._pull(x, s)

    def _span(self, t, s):  # the first and last index under node t (level s)
        st = (t << s) - self.size
        return st, min(st + (1 << s) - 1, self.m - 1)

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

    def _setLine(self, t, s, B, S):  # every index i under node t becomes B + S * i (plus its ancestors' tags)
        size = self.size
        if t >= size:
            self.val[t - size] = B + S * (t - size)
            return
        self.asg[t] = True
        self.base[t], self.step[t] = B, S
        mid = ((2 * t + 1) << (s - 1)) - size
        if mid < self.m:  # its bridge: any edge crossing the middle (the points are collinear)
            for sg, p, q, vp, vq in self.sides:
                p[t], q[t] = mid - 1, mid
                vp[t], vq[t] = sg * (B + S * (mid - 1)), sg * (B + S * mid)

    def _push(self, x, s):  # an assigned node about to be cut: its children take its line, its tag stays as an add
        if self.asg[x]:
            self.asg[x] = False
            for c in (2 * x, 2 * x + 1):
                if (c << (s - 1)) - self.size < self.m:
                    self._setLine(c, s - 1, 0, 0)

    def _ends(self, t, s, B, S, side):  # cursor t's two hull points (p1, y1), (p2, y2) on this side; one point?
        sg, p, q, vp, vq = side
        if t >= self.size:
            i = t - self.size
            y = sg * (self.val[i] + B + S * i)
            return i, y, i, y, True
        if self.asg[t]:  # collinear: the hull is the two ends
            i, j = self._span(t, s)
            B, S = B + self.base[t], S + self.step[t]
            return i, sg * (B + S * i), j, sg * (B + S * j), i == j
        i, j = p[t], q[t]
        return i, vp[t] + sg * (B + S * i), j, vq[t] + sg * (B + S * j), False

    def _down(self, t, s, B, S, go):  # a cursor moves to child go (0 left, 1 right); off an assigned node, to that end
        if self.asg[t]:
            i, j = self._span(t, s)
            k = j if go else i
            line = B + self.base[t] + (S + self.step[t]) * k
            return self.size + k, 0, line - self.val[k], 0  # (point k's leaf, with tags that give the line's value)
        return 2 * t + go, s - 1, B + self.base[t], S + self.step[t]

    def _pull(self, x, s):  # node x's bridges (x at level s has points on both sides), O(s)
        size, m, base, step, asg = self.size, self.m, self.base, self.step, self.asg
        mid = ((2 * x + 1) << (s - 1)) - size  # the first index in the right child
        for side in self.sides:
            sg, p, q, vp, vq = side
            # one cursor in each child, each with the tags it passed on the way down; each step rules out part of one
            # cursor's hull and moves that cursor down a level, until both are single points: the bridge's ends
            a, sa, aB, aS = 2 * x, s - 1, 0, 0
            b, sb, bB, bS = 2 * x + 1, s - 1, 0, 0
            while True:
                while b < size and not asg[b] and ((2 * b + 1) << (sb - 1)) - size >= m:  # b is just its left child
                    b, sb, bB, bS = 2 * b, sb - 1, bB + base[b], bS + step[b]
                p1, y1, p2, y2, oneA = self._ends(a, sa, aB, aS, side)
                p3, y3, p4, y4, oneB = self._ends(b, sb, bB, bS, side)
                if oneA and oneB:
                    break
                gapX, gapY = p3 - p2, y3 - y2
                goA = goB = -1  # which child a cursor moves to: 0 left, 1 right, -1 stays
                if not oneA:
                    dx1, dy1 = p2 - p1, y2 - y1
                    if gapY * dx1 >= dy1 * gapX:  # point 3 is on or above a's bridge line
                        goA = 0
                if goA == -1 and not oneB:
                    dx2, dy2 = p4 - p3, y4 - y3
                    if gapY * dx2 <= dy2 * gapX:  # point 2 is on or above b's bridge line
                        goB = 1
                if goA == -1 and goB == -1:
                    if oneB:
                        goA = 1
                    elif oneA:
                        goB = 0
                    elif (y2 * dx1 + dy1 * (mid - p2)) * dx2 > (y3 * dx2 - dy2 * (p3 - mid)) * dx1:  # (bridge lines at mid)
                        goA = 1
                    else:
                        goB = 0
                if goA != -1:
                    a, sa, aB, aS = self._down(a, sa, aB, aS, goA)
                else:
                    b, sb, bB, bS = self._down(b, sb, bB, bS, goB)
            p[x], q[x] = p2, p3
            vp[x] = y2 + sg * (base[x] + step[x] * p2)
            vq[x] = y3 + sg * (base[x] + step[x] * p3)

    def _update(self, x, s, l, r, B, S):  # every index i in l..r gains B + S * i
        st, en = self._span(x, s)
        if r < st or en < l:
            return
        if l <= st and en <= r:
            self._apply(x, B, S)
            return
        self._push(x, s)
        self._update(2 * x, s - 1, l, r, B, S)
        self._update(2 * x + 1, s - 1, l, r, B, S)
        if ((2 * x + 1) << (s - 1)) - self.size < self.m:
            self._pull(x, s)

    def _assign(self, x, s, l, r, v, aB, aS):  # every index in l..r becomes v (aB, aS: the tags above x)
        st, en = self._span(x, s)
        if r < st or en < l:
            return
        if l <= st and en <= r:
            self._setLine(x, s, v - aB, -aS)
            return
        self._push(x, s)
        aB, aS = aB + self.base[x], aS + self.step[x]
        self._assign(2 * x, s - 1, l, r, v, aB, aS)
        self._assign(2 * x + 1, s - 1, l, r, v, aB, aS)
        if ((2 * x + 1) << (s - 1)) - self.size < self.m:
            self._pull(x, s)

    def _lineBest(self, i, j, B, S, sg):  # the best of B + S * k over i <= k <= j: one of the ends
        u, v = B + S * i, B + S * j
        return (u if u > v else v) if sg > 0 else (u if u < v else v)

    def _walk(self, t, s, aB, aS, side):  # the best value under node t (tags aB, aS above it), following the bridges
        sg, p, q, vp, vq = side
        size, m, base, step, asg = self.size, self.m, self.base, self.step, self.asg
        while t < size:
            if asg[t]:
                i, j = self._span(t, s)
                return self._lineBest(i, j, aB + base[t], aS + step[t], sg)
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
        st, en = self._span(x, s)
        if r < st or en < l:
            return None
        if l <= st and en <= r:
            return self._walk(x, s, aB, aS, side)
        if self.asg[x]:
            return self._lineBest(max(l, st), min(r, en), aB + self.base[x], aS + self.step[x], side[0])
        aB += self.base[x]
        aS += self.step[x]
        u = self._query(2 * x, s - 1, l, r, aB, aS, side)
        v = self._query(2 * x + 1, s - 1, l, r, aB, aS, side)
        if u is None or v is None:
            return v if u is None else u
        return (u if u > v else v) if side[0] > 0 else (u if u < v else v)

    def _get(self, i):  # point i's value now: down from the root, stopping at an assigned node
        size, base, step, asg = self.size, self.base, self.step, self.asg
        B = S = 0
        for s in range(self.log, 0, -1):
            x = (i + size) >> s
            B += base[x]
            S += step[x]
            if asg[x]:
                return B + S * i
        return self.val[i] + B + S * i

    def _values(self):  # every point's value now, O(m)
        out = self.val[:]
        size, m, base, step, asg = self.size, self.m, self.base, self.step, self.asg

        def walk(x, s, B, S):
            st = (x << s) - size
            if st >= m:
                return
            if x >= size:
                out[st] += B + S * st
                return
            B, S = B + base[x], S + step[x]
            if asg[x]:
                for i in range(st, min(st + (1 << s), m)):
                    out[i] = B + S * i
                return
            walk(2 * x, s - 1, B, S)
            walk(2 * x + 1, s - 1, B, S)

        if m:
            walk(1, self.log, 0, 0)
        return out
'''

MEMBERS_CPP = '''\
    using W = __int128;  // (hull tests multiply a value by two index gaps)
    int m, size = 1, lg = 0;  // the tree holds the points (i, val[i]) for i < m; size = the power of two at or above m
    vector<S> val;  // val[i]: point i's value, not counting its ancestors' tags
    vector<S> base, step;  // an internal node's tag: every index i below it gains base + step * i ...
    vector<char> asg;  // ... or, if asg: every index i below it IS base + step * i (the nodes below are stale)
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
        base.assign(size, 0), step.assign(size, 0), asg.assign(size, 0);
    }

    // every bridge, bottom up, O(m)
    void bridges() {
        for (int s = 1; s <= lg; s++)
            for (int x = size >> s; x < size >> (s - 1); x++)
                if (!rightEmpty(x, s)) pull(x, s);  // (a node with nothing on its right is just its left child)
    }

    bool rightEmpty(int x, int s) const { return ((2 * x + 1) << (s - 1)) - size >= m; }  // node x at level s >= 1

    pair<int, int> span(int t, int s) const {  // the first and last index under node t (level s)
        int st = (t << s) - size;
        return {st, min(st + (1 << s) - 1, m - 1)};
    }

    // every index i under node t gains B + St * i
    void apply(int t, S B, S St) {
        if (t >= size) {
            val[t - size] += B + St * (t - size);
            return;
        }
        base[t] += B, step[t] += St;
        for (Side& sd : sides) sd.vp[t] += sd.sg * (B + St * sd.p[t]), sd.vq[t] += sd.sg * (B + St * sd.q[t]);
    }

    // every index i under node t becomes B + St * i (plus its ancestors' tags)
    void setLine(int t, int s, S B, S St) {
        if (t >= size) {
            val[t - size] = B + St * (t - size);
            return;
        }
        asg[t] = 1, base[t] = B, step[t] = St;
        if (rightEmpty(t, s)) return;
        int mid = ((2 * t + 1) << (s - 1)) - size;  // its bridge: any edge crossing the middle (the points are collinear)
        for (Side& sd : sides)
            sd.p[t] = mid - 1, sd.q[t] = mid, sd.vp[t] = sd.sg * (B + St * (mid - 1)), sd.vq[t] = sd.sg * (B + St * mid);
    }

    // an assigned node about to be cut: its children take its line, its tag stays as an add
    void push(int x, int s) {
        if (!asg[x]) return;
        asg[x] = 0;
        for (int c : {2 * x, 2 * x + 1})
            if (span(c, s - 1).first < m) setLine(c, s - 1, 0, 0);
    }

    // cursor t's two hull points (p1, y1), (p2, y2) on side sd, with the tags tB, tS passed above it; one point?
    bool ends(const Side& sd, int t, int s, S tB, S tS, S& p1, W& y1, S& p2, W& y2) const {
        if (t >= size) {
            p1 = p2 = t - size;
            y1 = y2 = (W)sd.sg * (val[t - size] + tB + tS * p1);
            return true;
        }
        if (asg[t]) {  // collinear: the hull is the two ends
            auto [i, j] = span(t, s);
            tB += base[t], tS += step[t];
            p1 = i, p2 = j, y1 = (W)sd.sg * (tB + tS * i), y2 = (W)sd.sg * (tB + tS * j);
            return i == j;
        }
        p1 = sd.p[t], p2 = sd.q[t];
        y1 = sd.vp[t] + (W)sd.sg * (tB + tS * p1), y2 = sd.vq[t] + (W)sd.sg * (tB + tS * p2);
        return false;
    }

    // a cursor moves to child go (0 left, 1 right); off an assigned node, to that end
    void down(int& t, int& s, S& B, S& St, int go) const {
        if (asg[t]) {
            auto [i, j] = span(t, s);
            int k = go ? j : i;
            S line = B + base[t] + (St + step[t]) * k;
            t = size + k, s = 0, B = line - val[k], St = 0;  // (point k's leaf, with tags that give the line's value)
            return;
        }
        B += base[t], St += step[t], t = 2 * t + go, s--;
    }

    // node x's bridges (x at level s has points on both sides), O(s)
    void pull(int x, int s) {
        W mid = ((2 * x + 1) << (s - 1)) - size;  // the first index in the right child
        for (Side& sd : sides) {
            // one cursor in each child, each with the tags it passed on the way down; each step rules out part of one
            // cursor's hull and moves that cursor down a level, until both are single points: the bridge's ends
            int a = 2 * x, sa = s - 1, b = 2 * x + 1, sb = s - 1;
            S aB = 0, aS = 0, bB = 0, bS = 0, p1, p2, p3, p4;
            W y1, y2, y3, y4;
            while (true) {
                while (b < size && !asg[b] && rightEmpty(b, sb)) bB += base[b], bS += step[b], b *= 2, sb--;
                bool oneA = ends(sd, a, sa, aB, aS, p1, y1, p2, y2), oneB = ends(sd, b, sb, bB, bS, p3, y3, p4, y4);
                if (oneA && oneB) break;
                W gapX = p3 - p2, gapY = y3 - y2, dx1 = p2 - p1, dy1 = y2 - y1, dx2 = p4 - p3, dy2 = y4 - y3;
                int goA = -1, goB = -1;  // which child a cursor moves to: 0 left, 1 right, -1 stays
                if (!oneA && gapY * dx1 >= dy1 * gapX) goA = 0;  // point 3 is on or above a's bridge line
                if (goA == -1 && !oneB && gapY * dx2 <= dy2 * gapX) goB = 1;  // point 2 is on or above b's
                if (goA == -1 && goB == -1) {
                    if (oneB) goA = 1;
                    else if (oneA) goB = 0;
                    else if ((y2 * dx1 + dy1 * (mid - p2)) * dx2 > (y3 * dx2 - dy2 * (p3 - mid)) * dx1) goA = 1;  // (at mid)
                    else goB = 0;
                }
                if (goA != -1) down(a, sa, aB, aS, goA);
                else down(b, sb, bB, bS, goB);
            }
            sd.p[x] = (int)p2, sd.q[x] = (int)p3;
            sd.vp[x] = S(y2 + (W)sd.sg * (base[x] + step[x] * p2));
            sd.vq[x] = S(y3 + (W)sd.sg * (base[x] + step[x] * p3));
        }
    }

    // every index i in l..r gains B + St * i
    void update(int x, int s, int l, int r, S B, S St) {
        auto [st, en] = span(x, s);
        if (r < st || en < l) return;
        if (l <= st && en <= r) return apply(x, B, St);
        push(x, s);
        update(2 * x, s - 1, l, r, B, St), update(2 * x + 1, s - 1, l, r, B, St);
        if (!rightEmpty(x, s)) pull(x, s);
    }

    // every index in l..r becomes v (aB, aS: the tags above x)
    void assign(int x, int s, int l, int r, S v, S aB, S aS) {
        auto [st, en] = span(x, s);
        if (r < st || en < l) return;
        if (l <= st && en <= r) return setLine(x, s, v - aB, -aS);
        push(x, s);
        aB += base[x], aS += step[x];
        assign(2 * x, s - 1, l, r, v, aB, aS), assign(2 * x + 1, s - 1, l, r, v, aB, aS);
        if (!rightEmpty(x, s)) pull(x, s);
    }

    // the best of B + St * k over i <= k <= j: one of the ends
    static S lineBest(int i, int j, S B, S St, int sg) {
        S u = B + St * i, v = B + St * j;
        return sg > 0 ? max(u, v) : min(u, v);
    }

    // the best value under node t (tags aB, aS above it), following the bridges
    S walk(const Side& sd, int t, int s, S aB, S aS) const {
        while (t < size) {
            if (asg[t]) {
                auto [i, j] = span(t, s);
                return lineBest(i, j, aB + base[t], aS + step[t], sd.sg);
            }
            bool right = !rightEmpty(t, s) && sd.vq[t] - sd.vp[t] + (W)sd.sg * aS * (sd.q[t] - sd.p[t]) > 0;  // rising
            aB += base[t], aS += step[t], t = 2 * t + right, s--;
        }
        return val[t - size] + aB + aS * (t - size);
    }

    // the best value over l..r (max side: max, min side: min), folded into res
    void query(const Side& sd, int x, int s, int l, int r, S aB, S aS, bool& any, S& res) const {
        auto [st, en] = span(x, s);
        if (r < st || en < l) return;
        S v;
        if (l <= st && en <= r) v = walk(sd, x, s, aB, aS);
        else if (asg[x]) v = lineBest(max(l, st), min(r, en), aB + base[x], aS + step[x], sd.sg);
        else {
            query(sd, 2 * x, s - 1, l, r, aB + base[x], aS + step[x], any, res);
            query(sd, 2 * x + 1, s - 1, l, r, aB + base[x], aS + step[x], any, res);
            return;
        }
        if (!any || (sd.sg > 0 ? v > res : v < res)) res = v, any = true;
    }

    S best(const Side& sd, int l, int r) const {
        bool any = false;
        S res = 0;
        query(sd, 1, lg, l, r, 0, 0, any, res);
        return res;
    }

    // point i's value now: down from the root, stopping at an assigned node
    S get(int i) const {
        S B = 0, St = 0;
        for (int s = lg; s > 0; s--) {
            int x = (i + size) >> s;
            B += base[x], St += step[x];
            if (asg[x]) return B + St * i;
        }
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
        B += base[x], St += step[x];
        if (asg[x]) {
            for (int i = st; i < min(st + (1 << s), m); i++) out[i] = B + St * i;
            return;
        }
        values(2 * x, s - 1, B, St, out), values(2 * x + 1, s - 1, B, St, out);
    }
'''
