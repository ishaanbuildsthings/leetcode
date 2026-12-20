n = int(input())
wanted = list(map(int,input().split()))
wanted = [x-1 for x in wanted]
components = []
deg = [0] * (n)
g = [[] for _ in range(n)]
for i, v in enumerate(wanted):
    person = i
    wants = wanted[i]
    deg[wants] += 1

stack = [node for node in range(n) if not deg[node]]
# print(stack)
processed = 0
while stack:
    unwanted = stack.pop()
    processed += 1
    deg[wanted[unwanted]] -= 1
    if not deg[wanted[unwanted]]:
        stack.append(wanted[unwanted])
print(n - processed)
