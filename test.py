from app import answer
cases=[('PM Kisan','answer'),('पीएम किसान','answer'),('कापूस','answer'),('soil test','answer'),('pesticide dosage','refuse'),('random movie','refuse'),('mandi price','refuse')]
passed=0
for q,w in cases:
 r=answer(q);ok=r['decision']==w;passed+=ok;print(q, r['decision'], 'PASS' if ok else 'FAIL')
print(f'{passed}/{len(cases)} routing tests passed; not field accuracy.')
