#!/usr/bin/env python3
"""Puts all sounds into a few files, audio/pack/<name>.bin. Run it after changing, adding or removing any mp3 or mouth json in audio/, and raise PK.v in index.html.
File: length of the index (4 bytes, little endian), index as JSON {id:[start,length]}, then the data. mp3 = <id>, mouth = <id>.json, effects = foley/<name>."""
import os,re,json,struct
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/audio/';os.makedirs(A+'pack',exist_ok=True);G={}
def of(i):
    if i.startswith('corin_'):return 'fx'
    if re.match(r'P\d|OP-|PD-|GS-',i):return 'P'
    g=i.split('-')[0]
    if g=='MT':g='M4'
    if g in('VS','EL'):g='M5'
    if g in('HR','EF','SW'):g='M6'
    return g if g in('M1','M2','M3','M4','M5','M6','LA','TK') else 'XT'
for f in sorted(os.listdir(A)):
    if f.endswith('.mp3'):G.setdefault(of(f[:-4]),{})[f[:-4]]=A+f
    elif f.endswith('.json'):G.setdefault(of(f[:-5]),{})[f]=A+f
for f in sorted(os.listdir(A+'foley')):
    if f.endswith('.mp3'):G.setdefault('loops' if f.startswith('L_') else 'fx',{})['foley/'+f[:-4]]=A+'foley/'+f
for g,L in G.items():
    J={};D=b''
    for i,p in L.items():b=open(p,'rb').read();J[i]=[len(D),len(b)];D+=b
    h=json.dumps(J,separators=(',',':')).encode();open(f'{A}pack/{g}.bin','wb').write(struct.pack('<I',len(h))+h+D);print(g,len(L),'files',round(len(D)/1e6,2),'MB')
