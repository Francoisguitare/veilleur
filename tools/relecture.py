"""Relit les voix enregistrées par reconnaissance vocale et signale celles qui ne disent pas leur texte.
python3 tools/relecture.py [paquet…]   (ELEVEN_API_KEY ; sans argument : tout, environ 50 minutes d'audio)
Une phrase courte part parfois dans une autre langue : supprimer sa clé et relancer tools/voix.mjs --fait suffit en général."""
import json,os,re,struct,subprocess,sys,unicodedata,difflib,urllib.request,urllib.error,uuid,concurrent.futures as cf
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
def stt(mp3):
    b='----'+uuid.uuid4().hex; p=b''.join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k,v in (('model_id','scribe_v1'),('language_code','fr'),('tag_audio_events','false')))+f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'.encode()+mp3+f'\r\n--{b}--\r\n'.encode()
    r=urllib.request.Request('https://api.elevenlabs.io/v1/speech-to-text',p,{'xi-api-key':os.environ.get('ELEVEN_API_KEY','x'),'Content-Type':f'multipart/form-data; boundary={b}'}); return json.load(urllib.request.urlopen(r,timeout=90))
def un(x):
    p,k,t,mp3=x; j=stt(mp3); w=[y for y in j['words'] if y['type']=='word']; reste=len(mp3)*8/56000-(w[-1]['end'] if w else 0); return p,k,t,j['text'],difflib.SequenceMatcher(None,son(t),son(j['text']),autojunk=False).ratio(),reste
if __name__=='__main__':
    L=json.loads(subprocess.run(['node',os.path.join(ICI,'voix.mjs'),'--liste'],capture_output=True,text=True,check=True).stdout); packs={}; vu=set(); T=[]
    for p,k,t in L:
        if k in vu or len(sys.argv)>1 and p not in sys.argv[1:]: continue
        if p not in packs: b=open(os.path.join(SND,f'v_{p}.bin'),'rb').read(); n=struct.unpack('<I',b[:4])[0]; packs[p]=(json.loads(b[4:4+n]),b[4+n:])
        ix,d=packs[p]; vu.add(k); T.append((p,k,t,d[ix[k][0]:sum(ix[k])]))
    bad=0
    with cf.ThreadPoolExecutor(6) as ex:
        for p,k,t,e,s,r in ex.map(un,T):
            if s<.9 or r>.9: bad+=1; print(f'{s:.2f} fin muette {r:.1f}s {p} {k}\n   écrit   {t[:140]!r}\n   entendu {e[:140]!r}',flush=True)
    print(len(T),'phrases relues,',bad,'à écouter')
