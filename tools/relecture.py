"""Relit les répliques enregistrées par reconnaissance vocale et signale celles qui ne disent pas leur texte ou qui sont mal coupées.
python3 tools/relecture.py [paquet…] [--cles=clé,clé… ou fichier.json] [--sortie=fichier.json]   (ELEVEN_API_KEY ; sans argument : tout, un peu plus d'une heure de son)
La dernière ligne donne les clés à refaire : node tools/voix.mjs --fait --refaire=clé,clé…"""
import array,json,math,os,re,struct,subprocess,sys,time,unicodedata,difflib,urllib.request,urllib.error,uuid,concurrent.futures as cf
ICI=os.path.dirname(os.path.abspath(__file__)); SND=os.path.join(ICI,'..','snd')
U='zero un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize dix-sept dix-huit dix-neuf'.split(); D=['','','vingt','trente','quarante','cinquante','soixante']
def mots(n):
    if n<20: return U[n]
    if n<70: u=n%10; return D[n//10]+(' et un' if u==1 else ' '+U[u] if u else '')
    if n<80: return 'soixante '+U[n-60]
    if n<100: return 'quatre vingt '+(U[n-80] if n>80 else '')
    if n<1000: c,r=divmod(n,100); return (U[c]+' ' if c>1 else '')+'cent '+(mots(r) if r else '')
    m,r=divmod(n,1000); return (mots(m)+' ' if m>1 else '')+'mille '+(mots(r) if r else '')
REGLES=(('ph','f'),('qu','k'),('gu(?=[eiy])','g'),('eaux?|aux?','o'),('oe?u','u'),('eu','e'),('(ain|ein|ien|in|im|yn|un)(?![aeiouynm])','I'),('(an|am|en|em)(?![aeiouynm])','A'),('(on|om)(?![aeiouynm])','O'),('ai|ei|ay|ey','e'),('(er|ez|et|est|ee|ees|es|ent)$','e'),('c(?=[eiyI])','s'),('c(?!h)','k'),('ge(?=[ao])|j','j'),('h',''),('y','i'),('z','s'),('[stxdpe]+$',''),(r'(.)\1',r'\1'))
def son(s):  # écriture approchée des sons : « tirer » et « tirez » se valent
    s=s.lower().replace('œ','oe').replace('ç','s').replace('’',"'"); s=re.sub(r'(\d+)\s*h\s*(\d+)',lambda m:mots(int(m[1]))+' heures '+mots(int(m[2])),s); s=re.sub(r'\d+',lambda m:' '+mots(int(m[0]))+' ' if int(m[0])<1e5 else ' ',s); s=re.sub(r'\bmme\b','madame',s)
    s=''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn'); out=''
    for w in re.findall('[a-z]+',s):
        for a,b in REGLES: w=re.sub(a,b,w)
        out+=w
    return out
def dit(t): return re.sub(r'\[[^\]]*\]\s*','',t)  # les indications de jeu ne se prononcent pas
def stt(mp3):
    b='----'+uuid.uuid4().hex; p=b''.join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k,v in (('model_id','scribe_v2'),('language_code','fr'),('tag_audio_events','false')))+f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'.encode()+mp3+f'\r\n--{b}--\r\n'.encode()
    for e in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request('https://api.elevenlabs.io/v1/speech-to-text',p,{'xi-api-key':os.environ.get('ELEVEN_API_KEY','x'),'Content-Type':f'multipart/form-data; boundary={b}'}),timeout=60))
        except urllib.error.HTTPError as x:
            if x.code not in (429,500,502,503,504) or e==5: raise
        except (urllib.error.URLError,TimeoutError,ConnectionError):
            if e==5: raise
        time.sleep(1.5*(e+1))
def bords(mp3):  # niveau des 25 premières et dernières millisecondes, par rapport à la voix : un bord fort = un mot coupé
    r=subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-i','-','-ac','1','-ar','16000','-f','s16le','-'],input=mp3,capture_output=True).stdout; a=array.array('h'); a.frombytes(r[:len(r)//2*2]); n=len(a)
    db=lambda x:10*math.log10(sum(v*v for v in x)/max(1,len(x))+1); m=db(a); q=[i for i in range(0,n-160,160) if db(a[i:i+160])>m-16]; return db(a[320:720])-m,db(a[-1200:-800])-m,n/16000,(q[0]/16000 if q else 0),((n-q[-1])/16000 if q else 9)
def un(x):
    p,k,t,mp3=x; j=stt(mp3); w=[y for y in j['words'] if y['type']=='word']; d,f,s,q0,q1=bords(mp3); return dict(p=p,k=k,t=t,e=j['text'],r=round(difflib.SequenceMatcher(None,son(dit(t)),son(dit(j['text'])),autojunk=False).ratio(),3),duree=round(s,2),debit=round(len(dit(t))/s,1),reste=round(s-(w[-1]['end'] if w else 0),2),bord=[round(d,1),round(f,1)],parole=[round(q0,2),round(q1,2)])
if __name__=='__main__':
    A=[a for a in sys.argv[1:] if not a.startswith('--')]; S=[a[9:] for a in sys.argv[1:] if a.startswith('--sortie=')]; C=[a[7:] for a in sys.argv[1:] if a.startswith('--cles=')]; C=C and set(json.load(open(C[0])) if C[0].endswith('.json') else C[0].split(','))
    L=json.loads(subprocess.run(['node',os.path.join(ICI,'voix.mjs'),'--liste'],capture_output=True,text=True,check=True).stdout); packs={}; vu=set(); T=[]; absent=[]
    for p,k,t in L:
        if k in vu or A and p not in A or C and k not in C: continue
        if p not in packs: b=open(os.path.join(SND,f'v_{p}.bin'),'rb').read(); n=struct.unpack('<I',b[:4])[0]; packs[p]=(json.loads(b[4:4+n]),b[4+n:])
        ix,d=packs[p]; vu.add(k)
        if k not in ix: absent.append(k); continue
        T.append((p,k,t,d[ix[k][0]:sum(ix[k])]))
    R=[]; bad=[]
    with cf.ThreadPoolExecutor(8) as ex:
        for x in ex.map(un,T):
            R.append(x)
            if x['r']<.9 or x['reste']>1 or max(x['bord'])>-12: bad.append(x['k']); print(f"{x['r']:.2f} fin muette {x['reste']:.1f}s bords {x['bord']} {x['p']} {x['k']}\n   écrit   {x['t'][:150]!r}\n   entendu {x['e'][:150]!r}",flush=True)
    if S: json.dump(R,open(S[0],'w'),ensure_ascii=False)
    print(len(T),'répliques relues,',len(bad),'à revoir,',len(absent),'absentes'); print(','.join(bad))
