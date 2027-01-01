#!/bin/bash
# mon.sh start out max [part]
cd /home/claude/work; mkdir -p $2
PRE="$(cat mon.js);window.PART=${4:-null};${5:-}"
timeout 3000 python3 /home/claude/review-factory/tools/film/film.py ${REPO:-/home/claude/snap} $2 --start $1 --nodraw --mute --max $3 --pre "$PRE" --js "(()=>({r:__MON.rep(),err:__MON.err,E:__ERR.slice(0,8)}))()" > $2.log 2>&1
python3 - $2.log <<'Q'
import sys,json
for l in open(sys.argv[1]):
    if l.startswith('JS '):
        d=json.loads(l[3:]);print(len(d['r']),d.get('err'),d['E'])
        for x in sorted(d['r']):print(x[:330])
    elif l.startswith(('scene','!!','END','PAGE','Trace')):print(l[:200].strip())
Q
