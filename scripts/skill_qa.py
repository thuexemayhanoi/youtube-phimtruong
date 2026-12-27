#!/usr/bin/env python3
"""Offline, deterministic contract tests for studio skills. No remote calls or media publishing."""
from __future__ import annotations
import argparse, copy, csv, json, re, subprocess, sys, tempfile, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FIX=ROOT/'qa/fixtures'
PILOT=json.loads((ROOT/'docs/pilots/manifest-vn-sttt.json').read_text())
ASSETS={a['id']:a for a in PILOT['assets']}
PROFILES={(854,480),(1280,720),(1920,1080)}

def get(obj, path):
    for token in path.split('.'):
        obj=obj[int(token)] if isinstance(obj,list) else obj[token]
    return obj

def apply_rule(obj, rule):
    path, op, goal=rule
    try:
        v=get(obj,path)
        if op=='eq': return v==goal
        if op=='ne': return v!=goal
        if op=='ge': return isinstance(v,(int,float)) and not isinstance(v,bool) and v>=goal
        if op=='le': return isinstance(v,(int,float)) and not isinstance(v,bool) and v<=goal
        if op=='between': return isinstance(v,(int,float)) and not isinstance(v,bool) and goal[0]<=v<=goal[1]
        if op=='one_of': return v in goal
        if op=='contains': return goal in v
        if op=='nonempty': return isinstance(v,(str,list,dict)) and bool(v)
        if op=='count': return len(v)==goal
        if op=='unique': return len(v)==len(set(v))
        if op=='positive': return all(isinstance(x,(int,float)) and not isinstance(x,bool) and x>0 for x in v)
        if op=='sum_eq': return sum(v)==goal
        if op=='mul_eq': return v*get(obj,goal[0])==get(obj,goal[1])
        if op=='ratio_le': return get(obj,goal[0])>0 and v/get(obj,goal[0])<=goal[1]
        if op=='diff_ge': return v-get(obj,goal[0])>=goal[1]
        if op=='max_le': return max(v)<=goal
        if op=='all_eq': return all(x==goal for x in v) and bool(v)
        if op=='all_in': return all(x in goal for x in v) and bool(v)
        if op=='not_contains': return goal not in v
        if op=='ordered': return list(v)==sorted(v) and len(v)==len(set(v))
        if op=='regex': return isinstance(v,str) and re.fullmatch(goal,v) is not None
        if op=='same_as': return v==get(obj,goal)
        if op=='different_from': return v!=get(obj,goal)
        if op=='physics_accel': return len(v)>2 and all(abs((v[i+1]-2*v[i]+v[i-1])*24**2-goal)<1e-6 for i in range(1,len(v)-1))
        if op=='asset_alpha_fraction':
            meta=ASSETS[get(obj,'alpha_ids')[0]]['alpha']; return v==[meta['transparent_frac'],meta['opaque_frac']]
        if op=='valid_score': return bool(v) and all(isinstance(n,(int,float)) and 7<=n<=10 for n in v)
        if op=='duration_matches': return v*get(obj,'fps')==get(obj,'frames')
        if op=='asset_ids': return isinstance(v,list) and bool(v) and len(v)==len(set(v)) and all(x in ASSETS for x in v)
        if op=='asset_pass':
            return isinstance(v,list) and bool(v) and all(x in ASSETS and ASSETS[x]['status']=='PASS' for x in v)
        if op=='motion_hold':
            return isinstance(v,list) and bool(v) and all(x in ASSETS and 'HOLD' in ASSETS[x].get('motion_status','') for x in v)
        if op=='profile': return tuple(v) in PROFILES
        if op=='has_keys': return all(k in v for k in goal)
        if op=='asset_alpha': return isinstance(v,list) and bool(v) and all(ASSETS[x].get('alpha',{}).get('alpha_verified') is True for x in v)
        if op=='asset_rights': return isinstance(v,list) and bool(v) and all(bool(ASSETS[x].get('rights')) for x in v)
        if op=='partition':
            return bool(v) and all(len(r)==2 and all(isinstance(i,int) for i in r) and r[0]<r[1] for r in v) and v[0][0]==0 and v[-1][1]==get(obj,goal) and all(a[1]==b[0] for a,b in zip(v,v[1:]))
        if op=='span_le': return all(b-a<=goal for a,b in v)
        if op=='monotonic': return bool(v) and all(a<=b for a,b in zip(v,v[1:]))
        if op=='camera_semantics':
            before,after=get(obj,'camera_start'),get(obj,'camera_end')
            lens1,lens2=get(obj,'lens_start'),get(obj,'lens_end')
            return (v=='locked' and before==after and lens1==lens2) or (v=='dolly' and before!=after and lens1==lens2) or (v=='zoom' and before==after and lens1!=lens2) or (v=='pan' and before==after and lens1==lens2 and get(obj,'rotation_start')!=get(obj,'rotation_end'))
        if op=='hist_clip':
            return len(v)==256 and all(isinstance(n,int) and n>=0 for n in v) and sum(v)>0 and max(v[0],v[-1])/sum(v)<=goal
        if op=='min_ge': return bool(v) and min(v)>=goal
        if op=='endstate_gap': return abs(v-get(obj,goal[0]))<=goal[1]
        if op=='range_len': return v[1]-v[0]>=goal[0] and v[1]-v[0]<=goal[1]
        if op=='alpha_fractions': return len(v)==2 and all(0<x<1 for x in v) and sum(v)<=1
        if op=='memory_rgba':
            w,h=get(obj,'profile'); layers=get(obj,'layers'); return w*h*4*layers/(1024**2)<=v
        if op=='text_len_le': return isinstance(v,str) and len(v)<=goal
        if op=='byte_len_le': return isinstance(v,str) and len(v.encode('utf-8'))<=goal
        if op=='chapter_times': return len(v)>=3 and v[0]==0 and all(b-a>=10 for a,b in zip(v,v[1:])) and get(obj,goal)-v[-1]>=10
        if op=='release_collision_free': return v not in get(obj,goal)
        if op=='captions': return bool(v) and all(len(c)==3 and 0<=c[0]<c[1]<=get(obj,goal) and isinstance(c[2],str) and bool(c[2].strip()) for c in v) and all(a[1]<=b[0] for a,b in zip(v,v[1:]))
        if op=='pixel_delta': return len(v)==len(get(obj,goal[0])) and max(abs(a-b) for a,b in zip(v,get(obj,goal[0])))<=goal[1]
        if op=='hash_sha256': return isinstance(v,str) and re.fullmatch(r'[0-9a-f]{64}',v) is not None
        if op=='no_overlap':
            return bool(v) and all(isinstance(x,list) and len(x)==2 and x[0]>=0 and x[0]<x[1] for x in v) and all(a[1]<=b[0] for a,b in zip(v,v[1:]))
    except (TypeError,ValueError,KeyError,IndexError):
        return False
    raise ValueError(f'Unknown rule {op}')

def rules_ok(obj,rules):
    return [f'{p}:{o}' for p,o,g in rules if not apply_rule(obj,[p,o,g])]

def validate(spec):
    slug=spec['slug']; rules=spec['rules']; fixture=spec['fixture']
    if not rules: raise ValueError('empty rules')
    positive=not rules_ok(fixture,rules)
    negative=[]
    for idx, r in enumerate(rules):
        # A dedicated invalid input is required for every rule.
        bad=copy.deepcopy(fixture)
        path,op,_=r
        try:
            target=bad
            fields=path.split('.')
            for key in fields[:-1]:
                target=target[int(key)] if isinstance(target,list) else target[key]
            if isinstance(target,list):
                target[int(fields[-1])]=None
            else:
                del target[fields[-1]]
            misses=rules_ok(bad,rules)
            negative.append(f'{path}:{op}' in misses)
        except (KeyError,IndexError,TypeError):
            negative.append(False)
    semantic_cases=spec.get('negative_cases',[])
    semantic=[]
    for case in semantic_cases:
        semantic.append(bool(rules_ok(case,rules)))
    skill=ROOT/spec['skill_path']
    text=skill.read_text()
    structure=(text.startswith('---\n') and f'name: {skill.parent.name}\n' in text and 'description:' in text and 'QA_CONTRACT.md' in text and (skill.parent/'QA_CONTRACT.md').exists() and f'--skill {slug}' in text)
    # Maximum 8 points for reproducible offline contract evidence; 2 reserved for live production/artistic validation.
    score=round(2*bool(structure)+3*positive+1*(sum(negative)/len(negative))+2*(sum(semantic)/len(semantic_cases) if semantic_cases else 0),2)
    status='PASS' if score>=7 and structure and positive and all(negative) and semantic_cases and all(semantic) else 'HOLD'
    return {'slug':slug,'department':spec['department'],'skill_path':spec['skill_path'],'score':score,'status':status,'positive':positive,'rule_missing_rejected':sum(negative),'rule_count':len(negative),'semantic_rejected':sum(semantic),'semantic_count':len(semantic_cases),'scope':'offline contract / pilot fixture; NOT film or asset artistic QA'}

def check_context():
    counts={}
    for p in (ROOT/'docs').rglob('manifest-*.json'):
        d=json.loads(p.read_text()); rows=d.get('assets',[])
        ids=[a['id'] for a in rows]
        assert len(ids)==len(set(ids)),p
        counts[str(p.relative_to(ROOT))]={'count':len(rows),'PASS':sum(a.get('status')=='PASS' for a in rows),'HOLD':sum(a.get('status')=='HOLD' for a in rows)}
    assert len(ASSETS)==120
    assert ASSETS['VN-STTT-CH-012']['status']=='HOLD'
    assert ASSETS['VN-STTT-CH-014']['status']=='HOLD'
    assert 'HOLD' in PILOT['motion_status']
    assert 'NOT REAL MOTION' in PILOT['test_segment']['type']
    return counts

def media_smoke(write_evidence=False):
    """One 2s CPU test chart + silence, never production footage or music."""
    with tempfile.TemporaryDirectory(prefix='studio-skill-qa-') as td:
        file=Path(td)/'cpu-chart.mp4'
        start=time.monotonic()
        command=['ffmpeg','-v','error','-f','lavfi','-i','testsrc2=size=854x480:rate=24:duration=2','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-t','2','-c:v','libx264','-threads','2','-preset','ultrafast','-pix_fmt','yuv420p','-c:a','aac','-shortest',str(file)]
        subprocess.run(command,check=True,timeout=40,capture_output=True)
        p=json.loads(subprocess.run(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(file)],check=True,timeout=20,capture_output=True,text=True).stdout)
        v=next(x for x in p['streams'] if x['codec_type']=='video')
        a=next(x for x in p['streams'] if x['codec_type']=='audio')
        subprocess.run(['ffmpeg','-v','error','-i',str(file),'-f','null','-'],check=True,timeout=25,capture_output=True)
        chart=ROOT/'qa/evidence/cpu-test-frame.png' if write_evidence else Path(td)/'cpu-test-frame.png'
        subprocess.run(['ffmpeg','-v','error','-y','-ss','1','-i',str(file),'-frames:v','1','-threads','1',str(chart)],check=True,timeout=20,capture_output=True)
        assert chart.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
        assert (v['width'],v['height'])==(854,480) and v['avg_frame_rate']=='24/1'
        assert int(v['nb_read_frames'])==48 and int(a['sample_rate'])==48000
        return {'width':v['width'],'height':v['height'],'fps':v['avg_frame_rate'],'decoded_frames':int(v['nb_read_frames']),'sample_rate':int(a['sample_rate']),'duration_s':float(p['format']['duration']),'wall_s':round(time.monotonic()-start,3),'scope':'synthetic test chart and silence, CPU encode+full decode only; no artistic QA'}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--skill')
    parser.add_argument('--media',action='store_true')
    parser.add_argument('--input',type=Path,help='Validate a local handoff JSON against one selected fixture contract')
    parser.add_argument('--write-report',action='store_true')
    a=parser.parse_args()
    counts=check_context()
    specs=[json.loads(p.read_text()) for p in sorted(FIX.glob('*.json'))]
    if a.skill: specs=[s for s in specs if s['slug']==a.skill]
    if not specs: raise SystemExit('No fixture matched')
    if a.input:
        if len(specs)!=1 or a.write_report or a.media: parser.error('--input requires exactly one --skill, without --media/--write-report')
        data=json.loads(a.input.read_text(encoding='utf-8'))
        failed=rules_ok(data,specs[0]['rules'])
        print(json.dumps({'skill':specs[0]['slug'],'status':'HOLD' if failed else 'PASS','failed_rules':failed,'scope':'handoff contract only, not artistic QA'},ensure_ascii=False))
        return bool(failed)
    rows=[validate(s) for s in specs]
    summary={'source_manifests':counts,'skills':rows,'total':len(rows),'pass':sum(r['status']=='PASS' for r in rows),'hold':sum(r['status']=='HOLD' for r in rows)}
    if a.media: summary['media_smoke']=media_smoke(a.write_report)
    if a.write_report:
        if a.skill: raise SystemExit('Cannot overwrite full report for a single skill')
        path=ROOT/'qa/evidence/skill-qa.json'
        path.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
        with (ROOT/'qa/SKILL_CONTRACT_MATRIX.csv').open('w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    if any(r['status']!='PASS' for r in rows): return 1
    return 0
if __name__=='__main__': sys.exit(main())
