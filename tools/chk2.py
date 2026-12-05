import sys,os
sys.path.insert(0,'/opt/pumprdr'); os.chdir('/opt/pumprdr')
import services.chart as C
p = C.resolve('EQAvlWFDxGF2lXm67y4yzC17wYKD9A0guwPkMs1gOsM__NOT','ton')
print('lim80', len(C._fetch(p,'240',80,'ton')))
print('lim480', len(C._fetch(p,'240',480,'ton')))
