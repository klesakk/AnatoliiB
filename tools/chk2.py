import sys, os
sys.path.insert(0, '/opt/pumprdr'); os.chdir('/opt/pumprdr')
import services.chart as C
p = C.resolve('EQAvlWFDxGF2lXm67y4yzC17wYKD9A0guwPkMs1gOsM__NOT', 'ton')
print('pool', p)
for tf in ('5', '15', '60', '240', 'D'):
    cs = C.candles(p, tf, 80, 'ton', fresh=True)
    print(tf, len(cs), cs[0]['c'] if cs else None, cs[-1]['c'] if cs else None)
