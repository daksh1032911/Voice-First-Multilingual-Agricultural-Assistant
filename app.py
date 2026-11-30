from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import json, urllib.request, urllib.parse, time, re, os, hmac
import ssl
import certifi

ssl._create_default_https_context = lambda: ssl.create_default_context(
    cafile=certifi.where()
)
ROOT=Path(__file__).parent
os.chdir(ROOT)
LOG=[]
KB=json.loads((ROOT/'knowledge.json').read_text(encoding='utf-8'))
LANG={'en':'I do not have sufficient verified evidence. Contact your local KVK or Kisan Call Centre.','hi':'मेरे पास पर्याप्त प्रमाण नहीं हैं। स्थानीय कृषि विज्ञान केंद्र या किसान कॉल सेंटर से संपर्क करें।','mr':'माझ्याकडे पुरेसे प्रमाण नाही. स्थानिक कृषी विज्ञान केंद्र किंवा किसान कॉल सेंटरशी संपर्क साधा.'}
def answer(q,lang='en',city='Nagpur'):
 t=time.perf_counter(); q=q.lower(); lang=lang if lang in LANG else 'en'; r={'answer':LANG[lang],'decision':'refuse','source':'','score':0,'intent':'other'}
 def has(words): return any(w in q for w in words.split('|'))
 if has('dose|dosage|pesticide|कीटकनाशक|कीटनाशक|दवा|फवारणी|spray'):
  r['intent']='chemical safety'
 elif has('weather|rain|temperature|मौसम|हवामान|पाऊस|बारिश'):
  r['intent']='weather'
  try:
   def get(url):
    for attempt in range(2):
     try:
      req=urllib.request.Request(url,headers={'User-Agent':'AgriVoice/1.1','Accept':'application/json'})
      with urllib.request.urlopen(req,timeout=8) as f:return json.load(f)
     except Exception:
      if attempt:raise
      time.sleep(0.3)
   cities={'nagpur':(21.1458,79.0882),'pune':(18.5204,73.8567),'mumbai':(19.076,72.8777),'nashik':(19.9975,73.7898),'akola':(20.7002,77.0082),'नागपूर':(21.1458,79.0882),'नागपुर':(21.1458,79.0882),'पुणे':(18.5204,73.8567)}
   city=city.strip() or 'Nagpur'
   if city.lower() in cities:
    lat,lon=cities[city.lower()];g={'name':city,'latitude':lat,'longitude':lon}
   else:
    results=get('https://geocoding-api.open-meteo.com/v1/search?'+urllib.parse.urlencode({'name':city,'count':10,'countryCode':'IN'})).get('results',[])
    g=next((x for x in results if x.get('country_code')=='IN'),None)
    if not g:raise ValueError('Indian city not found; check spelling')
   w=get('https://api.open-meteo.com/v1/forecast?'+urllib.parse.urlencode({'latitude':g['latitude'],'longitude':g['longitude'],'current':'temperature_2m,relative_humidity_2m,precipitation','timezone':'Asia/Kolkata'}))['current']
   a={'en':f"{g['name']}: Temperature {w['temperature_2m']} °C, humidity {w['relative_humidity_2m']}%, precipitation {w['precipitation']} mm.",'hi':f"{g['name']}: तापमान {w['temperature_2m']} डिग्री, नमी {w['relative_humidity_2m']} प्रतिशत, वर्षा {w['precipitation']} मिमी।",'mr':f"{g['name']}: तापमान {w['temperature_2m']} अंश, आर्द्रता {w['relative_humidity_2m']} टक्के, पाऊस {w['precipitation']} मिमी."}
   r.update(answer=a[lang]+' '+w['time']+' — Open-Meteo',source='https://open-meteo.com/',decision='answer',score=1)
  except Exception as e:
   print('Weather API error:',type(e).__name__,str(e),flush=True)
   r['reason']='Live weather unavailable; check server console for API error. No invented values.'
 elif has('mandi|price|भाव|बाजार|कीमत|मंडी|दर'):
  r.update(intent='market',source='https://agmarknet.gov.in/',reason='Live market credentials or commodity/market details unavailable.')
  key=os.getenv('DATA_GOV_API_KEY'); commodity=next((x for x in ['Cotton','Wheat','Rice','Onion','Soyabean','Tomato'] if x.lower() in q),None)
  if key and commodity:
   try:
    url='https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070?'+urllib.parse.urlencode({'api-key':key,'format':'json','limit':5,'filters[commodity]':commodity,'filters[district]':city})
    with urllib.request.urlopen(url,timeout=8) as f: rows=json.load(f)['records']
    x=rows[0]; r.update(answer=f"{x['market']} — {commodity}: ₹{x['modal_price']}/quintal ({x['arrival_date']}). Agmarknet / data.gov.in",decision='answer',score=1,source='https://data.gov.in/')
   except Exception:pass
 else:
  ranked=sorted(((sum(1 for k in x['keywords'] if k.lower() in q),x) for x in KB if x.get('approved')),key=lambda z:z[0],reverse=True)
  if ranked and ranked[0][0]>0:
   n,x=ranked[0]; r.update(answer=x[lang]+' — '+x['publisher'],source=x['url'],decision='answer',score=min(1,n/3),intent=x['intent'],evidence=x['id'])
 r['latency_ms']=round((time.perf_counter()-t)*1000,2); return r
class Handler(SimpleHTTPRequestHandler):
 def do_GET(self):
  if self.path=='/api/stats':return self.send_json({'total':len(LOG),'refused':sum(x['decision']=='refuse' for x in LOG),'average_ms':round(sum(x['latency_ms'] for x in LOG)/max(1,len(LOG)),2),'records':LOG[-30:]})
  if self.path=='/api/knowledge':return self.send_json(KB)
  return super().do_GET()
 def send_json(self,obj,status=200):
  b=json.dumps(obj,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def do_POST(self):
  try:
   d=json.loads(self.rfile.read(min(int(self.headers['Content-Length']),1000000)))
   if self.path=='/api/ask':
    r=answer(str(d.get('question',''))[:1000],d.get('lang','en'),str(d.get('city','Nagpur'))[:80]);LOG.append({k:r[k] for k in ['intent','decision','latency_ms']});return self.send_json(r)
   if self.path=='/api/approve':
    secret=os.getenv('ADMIN_TOKEN');
    if not secret or not hmac.compare_digest(str(d.get('token','')),secret):return self.send_json({'error':'Set ADMIN_TOKEN and authenticate'},403)
    x=d['record']; assert all(k in x for k in ['id','keywords','en','hi','mr','publisher','url','intent']); x['approved']=True;KB.append(x);(ROOT/'knowledge.json').write_text(json.dumps(KB,ensure_ascii=False,indent=2),encoding='utf-8');return self.send_json({'ok':True})
   return self.send_json({'error':'not found'},404)
  except Exception:return self.send_json({'error':'Invalid request'},400)
if __name__=='__main__':
 print('Open http://localhost:8000');ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
