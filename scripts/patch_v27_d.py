# -*- coding: utf-8 -*-
"""v27 · المرحلة د — مساعد ∞ يدعم أي مزوّد API (Gemini / OpenAI-compatible / Cohere)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "index.html"
src = PAGE.read_text(encoding="utf-8")
applied = []


def rep(old: str, new: str, label: str, count: int = 1):
    global src
    n = src.count(old)
    if n != count:
        raise SystemExit("✗ [%s] توقّع %d، وُجد %d\n%s" % (label, count, n, old[:200]))
    src = src.replace(old, new)
    applied.append(label)


def cut(start: str, end: str, replacement: str, label: str):
    global src
    i = src.find(start)
    if i < 0:
        raise SystemExit("✗ [%s] بداية غير موجودة" % label)
    j = src.find(end, i + len(start))
    if j < 0:
        raise SystemExit("✗ [%s] نهاية غير موجودة" % label)
    src = src[:i] + replacement + src[j:]
    applied.append(label)


# ── 1 · المزوّدات + التخزين المحلي
PROV = r"""
/* ============================================================
   v27 · مزوّدات الذكاء الحي — أي API وليس Gemini فقط
   القائمة مبنية على github.com/mnfst/awesome-free-llm-apis (مفتاح مجاني لكل مزوّد)
   + خيار «Custom OpenAI-Compatible» لأي خدمة تدعم /chat/completions.
   كل الإعدادات تبقى في localStorage على جهاز المستخدم فقط.
   ============================================================ */
const AI_PROVIDERS=[
  {id:'gemini',n:'Google Gemini',kind:'gemini',base:'https://generativelanguage.googleapis.com/v1beta',model:'gemini-2.5-flash',key:'https://aistudio.google.com/apikey',free:'مفتاح مجاني بلا بطاقة',note:'Native API · يقرأ الموديلات المتاحة لمفتاحك تلقائيًا.'},
  {id:'groq',n:'Groq',kind:'openai',base:'https://api.groq.com/openai/v1',model:'openai/gpt-oss-120b',key:'https://console.groq.com/keys',free:'طبقة مجانية بلا بطاقة',note:'استدلال فائق السرعة (LPU).'},
  {id:'openrouter',n:'OpenRouter',kind:'openai',base:'https://openrouter.ai/api/v1',model:'google/gemma-4-31b-it:free',key:'https://openrouter.ai/keys',free:'موديلات :free مجانية',note:'بوابة واحدة لعشرات الموديلات — أبقِ لاحقة :free.'},
  {id:'cohere',n:'Cohere',kind:'cohere',base:'https://api.cohere.com/v2',model:'command-a-03-2025',key:'https://dashboard.cohere.com/api-keys',free:'مفتاح Trial · 1000 طلب شهريًا',note:'Native /v2/chat — مناسب للعربية.'},
  {id:'cerebras',n:'Cerebras',kind:'openai',base:'https://api.cerebras.ai/v1',model:'llama-3.3-70b',key:'https://cloud.cerebras.ai/',free:'طبقة مجانية بلا بطاقة',note:'أسرع استدلال للنماذج المفتوحة.'},
  {id:'mistral',n:'Mistral',kind:'openai',base:'https://api.mistral.ai/v1',model:'mistral-small-latest',key:'https://console.mistral.ai/api-keys/',free:'طبقة مجانية للتجربة',note:'موديلات أوروبية سريعة.'},
  {id:'cloudflare',n:'Cloudflare Workers AI',kind:'openai',base:'https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/v1',model:'@cf/meta/llama-3.3-70b-instruct-fp8-fast',key:'https://dash.cloudflare.com/profile/api-tokens',free:'10,000 Neurons يوميًا',note:'يحتاج Account ID — ضعه في الحقل الإضافي.'},
  {id:'github',n:'GitHub Models',kind:'openai',base:'https://models.github.ai/inference',model:'openai/gpt-4o-mini',key:'https://github.com/settings/tokens',free:'مجاني بحساب GitHub',note:'استخدم Personal Access Token.'},
  {id:'zai',n:'Z AI (Zhipu)',kind:'openai',base:'https://open.bigmodel.cn/api/paas/v4',model:'glm-4.7-flash',key:'https://open.bigmodel.cn/usercenter/apikeys',free:'موديلات مجانية دائمة',note:'GLM مجاني بلا بطاقة.'},
  {id:'axforge',n:'AxForge',kind:'openai',base:'https://api.axforge.ai/v1',model:'qwen3.8-27b',key:'https://console.axforge.ai/',free:'3 ملايين توكن / 30 يومًا',note:'نماذج مفتوحة مستضافة في أوروبا.'},
  {id:'gonka',n:'Gonka Broker',kind:'openai',base:'https://proxy.gonkabroker.com/v1',model:'MiniMaxAI/MiniMax-M2.7',key:'https://app.gonkabroker.com/signup',free:'~1 مليون توكن شهريًا',note:'قائمة الموديلات تتغيّر — حدّثها من /v1/models.'},
  {id:'nvidia',n:'NVIDIA NIM',kind:'openai',base:'https://integrate.api.nvidia.com/v1',model:'nvidia/nemotron-3-ultra-550b-a55b',key:'https://build.nvidia.com/explore/discover',free:'مجاني بعضوية المطوّرين',note:'أكثر من 100 موديل.'},
  {id:'kilo',n:'Kilo Code',kind:'openai',base:'https://api.kilo.ai/api/gateway',model:'kilo-auto/free',key:'https://app.kilo.ai/profile',free:'موديلات مجانية بلا مفتاح',note:'kilo-auto/free يوجّه تلقائيًا للمجاني.'},
  {id:'ovh',n:'OVHcloud AI Endpoints',kind:'openai',base:'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1',model:'gpt-oss-120b',key:'https://www.ovhcloud.com/en/public-cloud/ai-endpoints/catalog/',free:'طبقة مجهولة بلا مفتاح',note:'يمكن تركه بلا مفتاح (حدّثه في الحقل إن وضعت).'},
  {id:'modelscope',n:'ModelScope',kind:'openai',base:'https://api-inference.modelscope.cn/v1',model:'Qwen/Qwen3.5-27B',key:'https://modelscope.cn/my/myaccesstoken',free:'استدلال مجاني للمسجّلين',note:'يتطلب ربط Alibaba Cloud.'},
  {id:'runcrate',n:'Runcrate',kind:'openai',base:'https://api.runcrate.ai/v1',model:'openai/gpt-oss-120b',key:'https://www.runcrate.ai/dashboard/api-keys',free:'مجاني بدخول GitHub',note:'حصة أسبوعية لكل حساب GitHub.'},
  {id:'siliconflow',n:'SiliconFlow',kind:'openai',base:'https://api.siliconflow.cn/v1',model:'XingChenAGI/Xing4.0-29B',key:'https://cloud.siliconflow.cn/account/ak',free:'موديلات مجانية دائمة',note:'يتطلب تحقق هوية.'},
  {id:'aion',n:'Aion Labs',kind:'openai',base:'https://api.aionlabs.ai/v1',model:'aion-labs/aion-2.0',key:'https://www.aionlabs.ai/app/api-keys/',free:'15 طلب/دقيقة مجانًا',note:'متخصص في السرد ورواية القصص.'},
  {id:'llm7',n:'LLM7.io',kind:'openai',base:'https://api.llm7.io/v1',model:'gpt-oss:20b',key:'https://token.llm7.io',free:'بلا مفتاح أصلًا',note:'مزاج متغيّر — قد يتوقف بلا إشعار.'},
  {id:'custom',n:'Custom OpenAI-Compatible',kind:'openai',base:'',model:'',key:'',free:'أي خدمة تدعم /chat/completions',note:'أدخل Base URL كاملًا (مثل https://api.example.com/v1) واسم الموديل.'}
];
const AICFG_LS='inf_ai_cfg';
function aiCfg(){
  let o={}; try{ o=JSON.parse(localStorage.getItem(AICFG_LS)||'{}')||{}; }catch(e){ o={}; }
  const pid=o.pid||'gemini';
  const P=AI_PROVIDERS.find(x=>x.id===pid)||AI_PROVIDERS[0];
  let key=String(o.key||'').trim();
  if(!key){ try{ key=(localStorage.getItem(GEMINI_LS)||'').trim(); }catch(e){} }
  return {pid:P.id, kind:P.kind, base:String(o.base||P.base||'').trim(), model:String(o.model||P.model||'').trim(), key:key, acct:String(o.acct||'').trim()};
}
function aiCfgSave(c){
  try{ localStorage.setItem(AICFG_LS, JSON.stringify({pid:c.pid,base:c.base,model:c.model,key:c.key,acct:c.acct})); }catch(e){}
  try{ if(c.key && c.pid!=='gemini') localStorage.removeItem(GEMINI_LS); }catch(e){}
}
function aiProvider(id){ return AI_PROVIDERS.find(x=>x.id===(id||aiCfg().pid)) || AI_PROVIDERS[0]; }
function aiBase(c){
  let b=(c.base||'').replace(/\/+$/,'');
  if(c.acct) b=b.replace('{account_id}', c.acct);
  return b;
}
function aiReady(){
  const c=aiCfg();
  if(c.pid==='llm7' || c.pid==='ovh') return !!(c.base&&c.model);
  return !!(c.key && c.base && c.model && aiBase(c).indexOf('{account_id}')<0);
}
function aiLabel(){
  const c=aiCfg(), P=aiProvider(c.pid);
  return P.n + (c.model?' · '+c.model:'');
}
"""
rep("const GEMINI_LS='inf_gemini_key';\n", "const GEMINI_LS='inf_gemini_key';\n" + PROV, "قائمة المزوّدات والإعدادات")

rep("""function getGeminiKey(){ try{ return (localStorage.getItem(GEMINI_LS)||'').trim(); }catch(e){ return ''; } }
function setGeminiKey(k){ try{ if(k) localStorage.setItem(GEMINI_LS,k); else localStorage.removeItem(GEMINI_LS); }catch(e){} }
function geminiLive(){ return !!getGeminiKey(); }""",
"""function getGeminiKey(){ return aiCfg().key; }
function setGeminiKey(k){
  const c=aiCfg(); c.key=String(k||'').trim(); aiCfgSave(c);
  try{ if(c.pid==='gemini'){ if(k) localStorage.setItem(GEMINI_LS,k); else localStorage.removeItem(GEMINI_LS); } }catch(e){}
}
function geminiLive(){ return aiReady(); }""",
    "دوال المفتاح تقرأ الإعداد الجديد")

# ── 2 · نص التلميح
rep("(geminiLive()?'الذكاء الحي مفعّل — Gemini':'محرك ∞ المحلي — بلا مفتاح وبلا انتظار')",
    "(geminiLive()?('الذكاء الحي مفعّل — '+aiLabel()):'محرك ∞ المحلي — بلا مفتاح وبلا انتظار')",
    "تلميح الوضع")

# ── 3 · الاستدعاء: Gemini Native + OpenAI-compatible + Cohere
cut("async function geminiCall(q){", "\nfunction searchAll(q){",
r"""async function aiCall(q){
  const c=aiCfg(), P=aiProvider(c.pid);
  const hist=CHAT.filter(m=>m.role!=='bot'||!m.pending).slice(-6)
    .map(m=>({role:m.role==='user'?'user':'assistant', text:String(m.plain||'').trim()}))
    .filter(m=>m.text);
  const sys=CHAT_SYS+'\n\n[سياق المنصة الحيّة — اعتمد عليه أولًا]\n'+platformContext();
  if(c.pid==='gemini') return geminiNative(q, c, sys, hist);
  if(P.kind==='cohere') return cohereCall(q, c, sys, hist);
  return openaiCall(q, c, sys, hist);
}
async function geminiCall(q){ return aiCall(q); }

/* Gemini Native: generateContent + قراءة الموديلات المتاحة للمفتاح */
async function geminiNative(q, c, sys, hist){
  const key=c.key;
  if(!key) throw new Error('لا يوجد مفتاح لهذا المزوّد');
  const base=aiBase(c) || 'https://generativelanguage.googleapis.com/v1beta';
  const contents=hist.map(m=>({role:m.role==='user'?'user':'model', parts:[{text:m.text}]}))
    .concat([{role:'user', parts:[{text:q}]}]);
  let models=[c.model].filter(Boolean);
  try{
    const live=await geminiModels(key);
    models=[...new Set(models.concat(live.length?live:[]))].slice(0,5);
  }catch(e){}
  if(!models.length) models=['gemini-2.5-flash'];
  let lastErr=null, grounding=true;
  for(const model of models){
    for(let attempt=0;attempt<2;attempt++){
      try{
        const url=base.replace(/\/+$/,'')+'/models/'+model+':generateContent?key='+encodeURIComponent(key);
        const body={contents, systemInstruction:{parts:[{text:sys}]}, generationConfig:{temperature:.45,maxOutputTokens:1100}};
        if(grounding) body.tools=[{googleSearch:{}}];
        const r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
        const d=await r.json().catch(()=>({}));
        if(!r.ok){
          const msg=(d&&d.error&&d.error.message)||('HTTP '+r.status);
          lastErr=new Error(msg+' ['+r.status+']');
          if(body.tools && /tool|google_search|grounding|unsupported|invalid/i.test(msg)){ grounding=false; continue; }
          if(r.status===429 && attempt===0){ await new Promise(z=>setTimeout(z,1400)); continue; }
          break;
        }
        const cand=(d.candidates&&d.candidates[0])||null;
        const txt=((cand&&cand.content&&cand.content.parts)||[]).map(p=>p.text||'').join('\n').trim();
        if(txt) return {text:txt, model:model};
        const fr=(cand&&cand.finishReason)||'';
        throw new Error('رد فارغ'+(fr?' ('+fr+')':''));
      }catch(e){ lastErr=e; }
    }
  }
  throw lastErr||new Error('تعذر الاتصال بـGemini');
}

/* OpenAI-compatible: POST /chat/completions */
async function openaiCall(q, c, sys, hist){
  const base=aiBase(c);
  if(!base || !c.model) throw new Error('أكمل Base URL واسم الموديل في الإعدادات');
  if(base.indexOf('{account_id}')>=0) throw new Error('هذا المزوّد يحتاج Account ID في الإعدادات');
  const headers={'Content-Type':'application/json'};
  if(c.key) headers['Authorization']='Bearer '+c.key;
  const messages=[{role:'system',content:sys}].concat(hist.map(m=>({role:m.role,content:m.text})))
    .concat([{role:'user',content:q}]);
  const body={model:c.model, messages:messages, temperature:.45, max_tokens:1100, stream:false};
  if(/openrouter\.ai/i.test(base)){ headers['HTTP-Referer']='https://engraymanfm-oss.github.io/infinity-platform/'; headers['X-Title']='The Infinity Engineer'; }
  const r=await fetch(base.replace(/\/+$/,'')+'/chat/completions',{method:'POST',headers:headers,body:JSON.stringify(body)});
  const d=await r.json().catch(()=>({}));
  if(!r.ok){
    const msg=(d&&d.error&&(d.error.message||d.error))||('HTTP '+r.status);
    throw new Error(String(msg)+' ['+r.status+']');
  }
  const ch=(d.choices&&d.choices[0])||{};
  const txt=String((ch.message&&ch.message.content)||ch.text||'').trim();
  if(!txt) throw new Error('رد فارغ'+(ch.finish_reason?' ('+ch.finish_reason+')':''));
  return {text:txt, model:c.model};
}

/* Cohere v2: POST /chat */
async function cohereCall(q, c, sys, hist){
  const base=(aiBase(c)||'https://api.cohere.com/v2').replace(/\/+$/,'');
  const messages=[{role:'system',content:sys}].concat(hist.map(m=>({role:m.role==='user'?'user':'assistant',content:m.text})))
    .concat([{role:'user',content:q}]);
  const r=await fetch(base+'/chat',{method:'POST',
    headers:{'Content-Type':'application/json','Authorization':'Bearer '+c.key},
    body:JSON.stringify({model:c.model||'command-a-03-2025',messages:messages,temperature:.45,max_tokens:1100})});
  const d=await r.json().catch(()=>({}));
  if(!r.ok){
    const msg=(d&&d.message)||(d&&d.error&&d.error.message)||('HTTP '+r.status);
    throw new Error(String(msg)+' ['+r.status+']');
  }
  const parts=((d.message&&d.message.content)||[]).map(x=>x.text||'').join('\n').trim();
  if(!parts) throw new Error('رد فارغ');
  return {text:parts, model:c.model||'cohere'};
}

""", "منطق الاستدعاء متعدد المزوّدات")

# ── 4 · chatSend: أي مزوّد
rep("  const key=getGeminiKey();\n  let html=\'\', src=\'\', spoken=\'\';",
    "  const key=aiReady();\n  let html=\'\', src=\'\', spoken=\'\';", "send: جاهزية المزوّد")
rep("html=mdToHtml(r.text); src=\'Gemini · \'+r.model+\' · رد حي\';",
    "html=mdToHtml(r.text); src=aiLabel()+\' · رد حي\';", "send: اسم المزوّد")
rep("مو رد حي من Gemini.", "مو رد حي من المزوّد.", "send: نص الخطأ")

# ── 5 · شاشة الإعدادات كاملة
cut("function aiSetBuild(){", "\nfunction aiSetToggle(){", r"""function aiSetBuild(){
  const box=document.getElementById('aiSet'); if(!box || box.dataset.built) return;
  box.dataset.built='1';
  const c=aiCfg();
  const opts=AI_PROVIDERS.map(p=>'<option value="'+p.id+'"'+(p.id===c.pid?' selected':'')+'>'+escHtml(p.n)+'</option>').join('');
  box.innerHTML='<h3>⚙ إعدادات المساعد — أي API <button class="x" id="aiSetX" type="button">إغلاق ✕</button></h3>'
    +'<button class="back" id="aiSetBack" type="button">↩ رجوع للمحادثة</button>'
    +'<p>مساعد ∞ يشتغل فورًا بلا مفتاح من بيانات المنصة. ولو تبي إجابات حيّة أعمق، اختر أي مزوّد من القائمة (كلهم بمفاتيح مجانية) أو أضف خدمتك الخاصة المتوافقة مع OpenAI. كل شيء يُحفظ في متصفحك فقط ولا يُرسل لأي مكان غير المزوّد نفسه.</p>'
    +'<label for="aiProv">المزوّد</label><select id="aiProv" class="aiSel">'+opts+'</select>'
    +'<div class="aiHint" id="aiProvNote"></div>'
    +'<label for="aiBase">Base URL</label><input id="aiBase" type="text" dir="ltr" spellcheck="false" autocomplete="off" placeholder="https://api.example.com/v1">'
    +'<label for="aiModel">الموديل</label><input id="aiModel" type="text" dir="ltr" spellcheck="false" autocomplete="off" placeholder="model-name">'
    +'<label for="aiAcct" id="aiAcctLbl" style="display:none">Account ID (Cloudflare)</label><input id="aiAcct" type="text" dir="ltr" spellcheck="false" autocomplete="off" placeholder="account id" style="display:none">'
    +'<label for="aiKey">API Key</label><input id="aiKey" type="password" dir="ltr" spellcheck="false" autocomplete="off" placeholder="sk-... · AIza...">'
    +'<div class="row"><button class="save" id="aiKeySave" type="button">حفظ الإعداد</button><a class="ghost" id="aiKeyLink" href="https://aistudio.google.com/apikey" target="_blank" rel="noopener noreferrer">خذ مفتاح مجاني ↗</a></div>'
    +'<div class="row"><button class="ghost" id="aiKeyTest" type="button">اختبر الآن</button><button class="danger" id="aiKeyDel" type="button">حذف المفتاح من جهازي</button></div>'
    +'<span class="st" id="aiKeySt"></span>';
  const $id=id=>document.getElementById(id);
  const fill=()=>{
    const c2=aiCfg(), P=aiProvider(c2.pid);
    $id('aiBase').value=c2.pid==='custom'?(c2.base||''):(P.base||'');
    $id('aiModel').value=c2.pid==='custom'?(c2.model||''):(P.model||'');
    $id('aiKey').value='';
    $id('aiAcct').value=c2.acct||'';
    $id('aiProvNote').textContent=(P.free?P.free+' · ':'')+(P.note||'');
    $id('aiKeyLink').href=P.key||'#';
    const needsAcct=/cloudflare/.test(P.id);
    $id('aiAcct').style.display=needsAcct?'':'none';
    $id('aiAcctLbl').style.display=needsAcct?'':'none';
    const keyLbl=document.querySelector('label[for="aiKey"]');
    if(keyLbl) keyLbl.textContent = (P.id==='llm7'||P.id==='ovh')?'API Key (اختياري لهذا المزوّد)':'API Key';
  };
  const st=()=>{
    const el=$id('aiKeySt'); if(!el) return;
    const ok=aiReady();
    el.textContent=ok?('الذكاء الحي مفعّل ✓ — '+aiLabel()):'الوضع المحلي — بلا مفتاح';
    el.className='st'+(ok?' ok':'');
    const g=document.getElementById('palGear'); if(g) g.classList.toggle('live',ok);
    const h=document.getElementById('palHint');
    if(h && PAL_MODE==='chat') h.textContent=ok?('الذكاء الحي مفعّل — '+aiLabel()):'محرك ∞ المحلي — بلا مفتاح وبلا انتظار';
  };
  const closeSet=()=>{ box.classList.remove('on'); const w=document.getElementById('palWrap'); if(w) w.classList.remove('setOpen'); };
  $id('aiSetX').addEventListener('click',closeSet);
  $id('aiSetBack').addEventListener('click',closeSet);
  $id('aiProv').addEventListener('change',()=>{
    const pid=$id('aiProv').value;
    const P=aiProvider(pid);
    aiCfgSave({pid:pid, base:P.base||'', model:P.model||'', key:aiCfg().key&&aiCfg().pid!==pid?'':(aiCfg().key||''), acct:'');
    fill(); st();
  });
  $id('aiKeySave').addEventListener('click',()=>{
    const el=$id('aiKeySt');
    const cfg={pid:$id('aiProv').value, base:$id('aiBase').value.trim(), model:$id('aiModel').value.trim(),
               key:($id('aiKey').value||'').trim() || aiCfg().key, acct:$id('aiAcct').value.trim()};
    if(!cfg.base || !cfg.model){ el.textContent='أكمل Base URL واسم الموديل أولًا'; el.className='st bad'; return; }
    if(!cfg.key && cfg.pid!=='llm7' && cfg.pid!=='ovh'){ el.textContent='الصق مفتاح الـAPI أولًا (أو اختر مزوّدًا بلا مفتاح)'; el.className='st bad'; return; }
    aiCfgSave(cfg); $id('aiKey').value=''; st();
  });
  $id('aiKeyDel').addEventListener('click',()=>{
    const c2=aiCfg(); c2.key=''; aiCfgSave(c2);
    try{ localStorage.removeItem(GEMINI_LS); }catch(e){}
    $id('aiKey').value=''; st();
  });
  $id('aiKeyTest').addEventListener('click',async ()=>{
    const el=$id('aiKeySt');
    if(!aiReady()){ el.textContent='احفظ الإعداد أولًا، ثم اختبره'; el.className='st bad'; return; }
    el.textContent='جاري الاختبار مع '+aiLabel()+'…'; el.className='st';
    try{
      const r=await aiCall('اكتب كلمة واحدة: جاهز');
      el.textContent='الاتصال يعمل ✓ — رد من '+r.model; el.className='st ok';
    }catch(e){ el.textContent='ما اشتغل: '+geminiErrAr(e); el.className='st bad'; }
  });
  fill(); st();
}
""", "شاشة إعدادات المزوّدات")

# ── 6 · CSS لحقل الاختيار
rep(".aiSet .x{margin-inline-start:auto;",
    ".aiSet select.aiSel{width:100%;background:rgba(5,5,6,.55);border:1px solid rgba(56,117,176,.45);border-radius:10px;padding:9px 10px;color:#fff;font-family:inherit;font-size:.78rem}\n"
    ".aiSet .aiHint{font-size:.66rem;color:var(--dim);line-height:1.7;margin:5px 0 2px}\n"
    ".aiSet .x{margin-inline-start:auto;", "CSS اختيار المزوّد")

PAGE.write_text(src, encoding="utf-8")
print("✓ v27-d:", len(applied), "تعديلًا")
for a in applied:
    print("  ·", a)
