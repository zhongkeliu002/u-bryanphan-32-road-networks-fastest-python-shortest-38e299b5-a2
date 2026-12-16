import os

INF = 1 << 62


def solve():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(in_dir, name), "rb") as f:
        a = list(map(int, f.read().split()))

    out = []
    p = 1
    for _ in range(a[0]):
        n = a[p]
        m = a[p + 1]
        s = a[p + 2]
        p += 3
        hubs = a[p:p + s]
        p += s

        # CSR adjacency: counting sort of the roads by source node into
        # a flat head array plus one flat edge array, each road packed
        # as (w << 13) | v.  Strided slices pull the u / v / w columns
        # out of the flat integer list at C speed.
        end = p + 3 * m
        us = a[p:end:3]
        vs = a[p + 1:end:3]
        ws = a[p + 2:end:3]
        p = end
        head = [0] * (n + 1)
        for u in us:
            head[u + 1] += 1
        for i in range(n):
            head[i + 1] += head[i]
        edges = [0] * m
        cur = head[:]
        for u, v, w in zip(us, vs, ws):
            j = cur[u]
            cur[u] = j + 1
            edges[j] = (w << 13) | v

        # Multi-source Dijkstra over a binary radix heap.  Distances stay
        # below 2**33 (at most 4999 roads of at most 10**6 on a simple
        # path), so 34 buckets suffice: bucket k holds entries whose
        # distance differs from `last` (the last extracted minimum) first
        # at bit k-1; bucket 0 holds entries equal to `last`.  Entries
        # pack distance and node into one int, (d << 13) | v, since
        # n <= 5000 < 8192.  A bit mask tracks the non-empty buckets.
        dist = [INF] * n
        buckets = [[] for _ in range(34)]
        b0 = buckets[0]
        for h in hubs:
            dist[h] = 0
            b0.append(h)
        # Bound append methods, refreshed when a bucket list is
        # replaced during a refill; bucket 0's list never is.
        bapp = [b.append for b in buckets]
        b0pop = b0.pop
        mask = 0
        last = 0
        reached = 0
        total = 0
        while True:
            if not b0:
                # Refill bucket 0 from the lowest non-empty bucket:
                # its minimum becomes the new `last` and every entry
                # is re-bucketed against it (into strictly lower
                # buckets, so each entry moves O(33) times at most).
                # Setting a mask bit on every push is enough to track
                # non-empty buckets: only bucket 0 and a refilled
                # bucket ever empty, and bit 0 is ignored here.
                rest = mask & ~1
                if not rest:
                    break
                i = (rest & -rest).bit_length() - 1
                mask = rest & ~(1 << i)
                src = buckets[i]
                buckets[i] = []
                bapp[i] = buckets[i].append
                last = min(src) >> 13
                for x in src:
                    j = ((x >> 13) ^ last).bit_length()
                    bapp[j](x)
                    mask |= 1 << j
            x = b0pop()
            d = x >> 13
            u = x & 8191
            if d != dist[u]:
                continue
            reached += 1
            total += d
            if reached == n:
                break
            for e in edges[head[u]:head[u + 1]]:
                v = e & 8191
                nd = d + (e >> 13)
                if nd < dist[v]:
                    dist[v] = nd
                    k = (nd ^ last).bit_length()
                    bapp[k]((nd << 13) | v)
                    mask |= 1 << k
        out.append(f"{reached} {total}")

    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(out) + "\n")


solve()
