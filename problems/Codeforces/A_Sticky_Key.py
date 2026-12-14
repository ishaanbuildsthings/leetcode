t = int(input())
for _ in range(t):
    n = int(input())
    s = input()
    pieces = []
    piece = []
    for i, v in enumerate(s):
        if not piece:
            piece.append(v)
            continue
        if piece[-1] == v:
            piece.append(v)
            continue
        pieces.append(piece)
        piece = [v]
    pieces.append(piece)
    res = sum(1 if len(x) > 1 else 0 for x in pieces)
    print(res)