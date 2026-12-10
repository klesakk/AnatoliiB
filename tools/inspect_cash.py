p='/opt/pumprdr/tg.py'
L=open(p).read().split('\n')
def dump(a,b):
    for i in range(a-1,min(b,len(L))):
        print(i+1, L[i])
print('=== 4690-4800 ===')
dump(4690,4800)
print('=== 6440-6540 ===')
dump(6440,6540)
print('=== refs ===')
for i,s in enumerate(L,1):
    if '_cash' in s or '_mb' in s or 'по рынку' in s or 'продано' in s:
        print(i, s.strip()[:170])
