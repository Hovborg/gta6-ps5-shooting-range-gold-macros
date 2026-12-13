from frames import *
import json,shutil
store=ROOT/'outputs/Saloon-Beginner/Makroer'
store.mkdir(exist_ok=True,parents=True)
legacy=ROOT/'work/ranch/saloon'
game='GTA VI · Saloon Beginner · PS5'
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def save_new(name,data):
    if name.exists():
        if name.read_bytes()!=data:raise RuntimeError('Eksisterende fil er låst '+name.name)
        return
    with name.open('xb') as f:f.write(data)
def encode(x):return (json.dumps(x,indent=2,ensure_ascii=False)+'\n').encode()
def build():
    w=json.loads((legacy/'wn.json').read_bytes())['steps']
    v=json.loads((legacy/'vq.json').read_bytes())['steps']
    ds=json.loads((BASE/'224522_saved100/status.json').read_bytes())['events']
    here={e['name']:e for e in ds}
    rows=[]
    for i,offset in enumerate([160,5110,10100,14650,19450,24150]):
        n=i+1
        a=str(i*2)
        source='224522_saved100' if i<2 else 'vq'
        steps=(w if i<2 else v)[i*2]
        if i<2:assert here[a+'c']['count']==n and here[a+'a']['count']==i
        prefix=BASE/source if i<2 else ROOT/'work/ranch'
        pics=[prefix/(('' if i<2 else source)+a+k+'.png') for k in ('a','p','c')]
        row={'game':game, 'stage':n, 'format':'saloon-playback/1','source':source,
          'reference':'Saloon 4','settings':steps,'after_go_ms':offset,'screen_slot_ms':100 if i<2 else 162,
          'mode':'WN' if i<2 else 'VQ','timeline_origin':'reconstructed','evidence':{pic.name:digest(pic) for pic in pics}}
        f=store/f'Skive-{n:02d}.json'
        save_new(f,encode(row))
        rows.append(dict(file=f.name,sha256=digest(f)))
    save_new(store/'Originaler.json',encode(rows))
    return rows
def load_plan():
    manifest=store/'Originaler.json'
    if (BASE/'plan_lock.txt').read_text()!=digest(manifest):raise ValueError('Planen er ændret')
    rows=json.loads(manifest.read_bytes())
    plan=[]
    for i,e in enumerate(rows):
        if e['file']!=f'Skive-{i+1:02d}.json':raise ValueError('Ugyldig rækkefølge')
        f=store/e['file']
        if digest(f)!=e['sha256']:raise ValueError('Filen er ændret '+e['file'])
        r=json.loads(f.read_bytes())
        if r['game']!=game or r['stage']!=i+1:raise ValueError('Forkert spil')
        plan.append(r)
    return plan
if __name__=='__main__':
    build()
    save_new(BASE/'plan_lock.txt',digest(store/'Originaler.json').encode())
    print([(p['stage'],p['mode']) for p in load_plan()])
