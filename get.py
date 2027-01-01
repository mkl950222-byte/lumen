"""list.txt의 사람 녹음을 원래 공개 모음에서 받아 a/<열쇠>.mp3로 둔다. 이미 있는 것은 건너뛴다.
Tatoeba 녹음은 그대로, VCTK·SLR83·Thorsten-Voice의 WAV는 MP3로 바꾸고 크기만 고르게 맞춘다."""
import json,os,re,subprocess,sys,time,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
DS={'env':('sanchit-gandhi/vctk','default'),'ens':('ylacombe/english_dialects','southern_female'),
'det':('Thorsten-Voice/TV-44kHz-Full','TV-2021.02-Neutral'),'deu':('Thorsten-Voice/TV-44kHz-Full','TV-2022.10-Neutral')}
def get(u):
    with urllib.request.urlopen(u,timeout=40) as r:return r.read()
T={};os.makedirs('a',exist_ok=True)
def one(k):
    n=k.split('.')[0];f=f'a/{n}.mp3'
    if os.path.exists(f):return
    for i in range(6):
        try:
            if k[:3] in DS:
                d,c=DS[k[:3]];j=json.loads(get(f'https://datasets-server.huggingface.co/rows?dataset={urllib.parse.quote(d,safe="")}&config={c}&split=train&offset={n[3:]}&length=1'))['rows'][0]['row']
                w=f'/tmp/{n}.wav';open(w,'wb').write(get(j['audio'][0]['src']))
                v=subprocess.run(['ffmpeg','-i',w,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
                g=-2-float(re.search(r'max_volume: (\S+)',v)[1])
                subprocess.run(['ffmpeg','-y','-v','error','-i',w,'-af',f'volume={g}dB','-ac','1','-ar','24000','-b:a','48k',f],check=True)
                T[n]=j.get('text') or j.get('transcription') or ''
            else:
                b=get(f'https://api.tatoeba.org/v1/audios/{n[3:]}/file')
                if len(b)<1500:raise Exception('small')
                open(f,'wb').write(b)
            return
        except Exception as e:
            err=e;time.sleep(3*2**i)
    print('실패',k,err,flush=True)
K=open('list.txt').read().split();end=time.time()+float(sys.argv[1])
def go(k):
    if time.time()<end:one(k)
with ThreadPoolExecutor(2) as p,ThreadPoolExecutor(4) as q:
    for f in [(p if k[:3] in DS else q).submit(go,k) for k in K]:f.result()
t=json.load(open('texts.json')) if os.path.exists('texts.json') else {}
t.update(T);json.dump(t,open('texts.json','w'),ensure_ascii=False,indent=0)
print(len(os.listdir('a')),'/',len(K))
