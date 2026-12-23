t = int(input())
for _ in range(t):
    s = input()
    n = len(s)
    fail = False

    size = 1
    for i in range(n - 1, -1, -1):
        c = s[i]
        if c == 'S':
            size += (size + 1)
        else:
            # if size == 1:
            #     fail = True
            # size += (size - 1)
            if size == 1:
                fail = True
            size += 1
    if fail:
        print(-1)
    else:
        print(size)
