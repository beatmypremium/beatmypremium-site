// Beat My Premium product page enquiry form. Posts to the n8n lead flow v3.
// Automation only collects and acknowledges; a licensed broker gives any advice or quote.
(function(){
  var N8N_LEAD='https://layden.app.n8n.cloud/webhook/bmp-quote-lead-v3';
  var MAX_FILES=10, MAX_PDF=6*1024*1024, MAX_TOTAL=8*1024*1024;
  function attribution(){var o={};try{['gclid','gbraid','wbraid','utm_source','utm_medium','utm_campaign','utm_term','utm_content'].forEach(function(k){var v=sessionStorage.getItem('bmp_'+k);if(v)o[k]=v;});}catch(e){}return o;}
  function readAsDataURL(file){return new Promise(function(res,rej){var r=new FileReader();r.onload=function(){res(r.result);};r.onerror=function(){rej(new Error('read'));};r.readAsDataURL(file);});}
  // Photos are resized in the browser so a phone picture of a renewal notice stays small. PDFs go as they are.
  function shrinkImage(file){
    return readAsDataURL(file).then(function(url){return new Promise(function(res,rej){
      var img=new Image();img.onload=function(){
        var s=Math.min(1,2000/Math.max(img.width,img.height)),c=document.createElement('canvas');
        c.width=Math.round(img.width*s);c.height=Math.round(img.height*s);c.getContext('2d').drawImage(img,0,0,c.width,c.height);
        res({name:file.name.replace(/\.[^.]+$/,'')+'.jpg',type:'image/jpeg',data:c.toDataURL('image/jpeg',0.85).split(',')[1]});
      };img.onerror=function(){rej(new Error('Could not read '+file.name+'. Please email it to quotes@beatmypremium.com.au.'));};img.src=url;});});
  }
  function collectFiles(input){
    var fs=Array.prototype.slice.call((input&&input.files)||[]);
    if(!fs.length)return Promise.resolve([]);
    if(fs.length>MAX_FILES)return Promise.reject(new Error('Please upload up to '+MAX_FILES+' files.'));
    return Promise.all(fs.map(function(f){
      if(/^image\//.test(f.type))return shrinkImage(f);
      if(f.type==='application/pdf'||/\.pdf$/i.test(f.name)){
        if(f.size>MAX_PDF)return Promise.reject(new Error(f.name+' is over 6 MB. Please email it to quotes@beatmypremium.com.au instead.'));
        return readAsDataURL(f).then(function(u){return {name:f.name,type:'application/pdf',data:u.split(',')[1]};});
      }
      return Promise.reject(new Error(f.name+' is not a PDF or photo.'));
    })).then(function(out){
      var total=out.reduce(function(n,x){return n+x.data.length*0.75;},0);
      if(total>MAX_TOTAL)throw new Error('Your files are too large together. Please send the largest ones to quotes@beatmypremium.com.au.');
      return out;
    });
  }
  // Suburb lookup: type a suburb or postcode, pick from the list, and suburb, postcode and state fill together.
  // Data: /assets/au-suburbs.txt (Australian localities), fetched once, only when the field is first used.
  var SUB=null,subLoading=null;
  function loadSuburbs(){
    if(SUB)return Promise.resolve(SUB);if(subLoading)return subLoading;
    subLoading=fetch('/assets/au-suburbs.txt?v=20261220').then(function(r){if(!r.ok)throw 0;return r.text();}).then(function(t){
      SUB=t.split('\n').map(function(l){var p=l.split('|');return {n:p[0],p:p[1],s:p[2]};}).filter(function(x){return x.s;});return SUB;
    }).catch(function(){subLoading=null;return [];});
    return subLoading;
  }
  function titleCase(s){return s.toLowerCase().replace(/(^|[\s\-'(])([a-z])/g,function(m,a,b){return a+b.toUpperCase();}).replace(/\bMc([a-z])/g,function(m,a){return 'Mc'+a.toUpperCase();});}
  function findSuburbs(q){
    q=q.trim().toUpperCase();if(!SUB||q.length<2)return [];
    var out=[],i,x;
    if(/^\d{2,4}$/.test(q)){for(i=0;i<SUB.length&&out.length<8;i++){x=SUB[i];if(x.p.indexOf(q)===0)out.push(x);}return out;}
    for(i=0;i<SUB.length&&out.length<8;i++){x=SUB[i];if(x.n.indexOf(q)===0)out.push(x);}
    if(out.length<8)for(i=0;i<SUB.length&&out.length<8;i++){x=SUB[i];if(x.n.indexOf(' '+q)>0&&out.indexOf(x)<0)out.push(x);}
    return out;
  }
  function attachSuburbs(sub,pc,st){
    if(!sub)return;
    var wrap=sub.parentNode;wrap.classList.add('sg-wrap');
    var list=document.createElement('ul');list.className='sg';list.setAttribute('role','listbox');list.style.display='none';wrap.appendChild(list);
    sub.setAttribute('autocomplete','off');sub.setAttribute('role','combobox');sub.setAttribute('aria-autocomplete','list');sub.setAttribute('aria-expanded','false');
    var items=[],on=-1;
    function close(){list.style.display='none';sub.setAttribute('aria-expanded','false');on=-1;}
    function pick(x){sub.value=titleCase(x.n);pc.value=x.p;st.value=x.s;clearBad(sub);clearBad(pc);close();}
    function render(q){
      items=findSuburbs(q);list.innerHTML='';
      if(!items.length){close();return;}
      items.forEach(function(x){
        var li=document.createElement('li');li.setAttribute('role','option');li.appendChild(document.createTextNode(titleCase(x.n)));
        var sp=document.createElement('span');sp.textContent=x.s+' '+x.p;li.appendChild(sp);
        li.addEventListener('mousedown',function(e){e.preventDefault();pick(x);});
        li.addEventListener('touchend',function(e){e.preventDefault();pick(x);});
        list.appendChild(li);
      });
      list.style.display='block';sub.setAttribute('aria-expanded','true');on=-1;
    }
    function hi(){[].forEach.call(list.children,function(li,i){li.classList.toggle('on',i===on);if(i===on)li.scrollIntoView({block:'nearest'});});}
    sub.addEventListener('focus',loadSuburbs);
    sub.addEventListener('input',function(){st.value='';var q=sub.value;loadSuburbs().then(function(){if(document.activeElement===sub&&sub.value===q)render(q);});});
    sub.addEventListener('keydown',function(e){
      if(list.style.display==='none')return;
      if(e.key==='ArrowDown'){on=Math.min(items.length-1,on+1);hi();e.preventDefault();}
      else if(e.key==='ArrowUp'){on=Math.max(0,on-1);hi();e.preventDefault();}
      else if(e.key==='Enter'&&items.length){pick(items[on<0?0:on]);e.preventDefault();}
      else if(e.key==='Escape'){close();}
    });
    sub.addEventListener('blur',function(){setTimeout(close,150);});
    pc.addEventListener('focus',loadSuburbs);
    pc.addEventListener('input',function(){
      if(!/^\d{4}$/.test(pc.value))return;var v=pc.value;
      loadSuburbs().then(function(d){
        if(pc.value!==v)return;var m=d.filter(function(x){return x.p===v;});if(!m.length)return;
        var states=m.map(function(x){return x.s;}).filter(function(s,i,a){return a.indexOf(s)===i;});
        if(states.length===1)st.value=states[0];
        if(!sub.value.trim()&&m.length===1)pick(m[0]);
      });
    });
  }
  // Field errors: the field is outlined, a short message sits under it, and the first one is scrolled into view.
  function holder(el){return (el.type==='radio'&&el.closest('fieldset'))||el.closest('label')||el;}
  function clearBad(el){var h=holder(el);h.classList.remove('bad');el.removeAttribute('aria-invalid');var m=h.querySelector('.fmsg');if(m)m.remove();}
  function markBad(el,msg){
    var h=holder(el);h.classList.add('bad');if(el.setAttribute)el.setAttribute('aria-invalid','true');
    var m=h.querySelector('.fmsg');if(!m){m=document.createElement('span');m.className='fmsg';h.appendChild(m);}m.textContent=msg;
  }
  document.querySelectorAll('form.bmp-enquiry').forEach(function(f){
    var err=f.querySelector('.enq-err');
    function fail(m,el){err.textContent=m;err.hidden=false;(el?holder(el):err).scrollIntoView({block:'center',behavior:'smooth'});if(el&&el.focus&&el.type!=='radio')el.focus({preventScroll:true});}
    attachSuburbs(f.querySelector('[name=suburb]'),f.querySelector('[name=postcode]'),f.querySelector('[name=state]'));
    var fileIn=f.querySelector('input[name=files]'),fileList=f.querySelector('.enq-files');
    if(fileIn&&fileList)fileIn.addEventListener('change',function(){
      fileList.innerHTML='';
      Array.prototype.forEach.call(fileIn.files,function(x){var li=document.createElement('li');li.textContent=x.name+' ('+Math.max(1,Math.round(x.size/1024))+' KB)';fileList.appendChild(li);});
    });
    f.addEventListener('input',function(e){if(e.target.name)clearBad(e.target);if(!f.querySelector('.bad'))err.hidden=true;});
    f.addEventListener('change',function(e){if(e.target.name==='contactMethod'||e.target.name==='consent')clearBad(e.target);if(!f.querySelector('.bad'))err.hidden=true;});
    var started=false;
    f.addEventListener('focusin',function(){if(started)return;started=true;if(window.bmpTrack)bmpTrack('form_start',{page_path:location.pathname});});
    f.addEventListener('submit',async function(ev){
      ev.preventDefault();err.hidden=true;
      var d=new FormData(f),v=function(k){var x=d.get(k);return (typeof x==='string'?x:'').trim();},el=function(n){return f.querySelector('[name='+n+']');};
      if(v('website'))return; // honeypot
      f.querySelectorAll('.bad').forEach(function(h){h.classList.remove('bad');var m=h.querySelector('.fmsg');if(m)m.remove();});
      var bad=[];
      if(!v('firstName'))bad.push(['firstName','Please enter your first name.']);
      if(!v('lastName'))bad.push(['lastName','Please enter your last name.']);
      if(!v('email'))bad.push(['email','Please enter your email.']);
      else if(!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v('email')))bad.push(['email','Please check your email address.']);
      var ph=v('phone').replace(/[\s\-()]/g,'');
      if(!ph)bad.push(['phone','Please enter your mobile.']);
      else if(!/^(\+?61|0)[2-478]\d{8}$/.test(ph))bad.push(['phone','Please enter an Australian number, e.g. 0412 345 678.']);
      if(!/^\d{4}$/.test(v('postcode')))bad.push(['postcode','Please enter a 4 digit postcode.']);
      if(!v('contactMethod'))bad.push(['contactMethod','Please choose how we should contact you.']);
      if(!el('consent').checked)bad.push(['consent','Please tick the box so we can contact you about your enquiry.']);
      if(bad.length){
        bad.forEach(function(b){markBad(el(b[0]),b[1]);});
        return fail(bad.length===1?bad[0][1]:'Please fix the '+bad.length+' highlighted answers.',el(bad[0][0]));
      }
      var files=[];
      try{files=await collectFiles(fileIn);}catch(e){markBad(fileIn,e.message);return fail(e.message,fileIn);}
      var btn=f.querySelector('button[type=submit]');btn.disabled=true;btn.textContent=files.length?'Uploading…':'Sending…';
      var now=new Date().toISOString();
      var payload={firstName:v('firstName'),lastName:v('lastName'),email:v('email'),phone:v('phone'),company:v('company'),productType:v('productType'),currentPremium:v('currentPremium'),
        message:v('message'),suburb:v('suburb'),state:v('state'),postcode:v('postcode'),renewalDate:v('renewalDate'),contactMethod:v('contactMethod'),
        consent:{given:true,text:f.querySelector('.consent-text').textContent.trim(),at:now,page:location.pathname},
        submittedAt:now,source:'beatmypremium-site',page:location.pathname,attribution:attribution(),files:files};
      try{
        var r=await fetch(N8N_LEAD,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
        if(!r.ok)throw new Error('non-200');
        if(window.bmpTrack)bmpTrack('quote_request',{product:payload.productType,page_path:location.pathname,documents:files.length});
        f.hidden=true;var ok=f.parentNode.querySelector('.enq-ok');ok.hidden=false;ok.setAttribute('tabindex','-1');ok.focus();ok.scrollIntoView({block:'center',behavior:'smooth'});
      }catch(e){btn.disabled=false;btn.textContent='Send my enquiry';fail('Something went wrong. Please email quotes@beatmypremium.com.au and we will pick it up.');}
    });
  });
  // Mobile: a fixed "Try to beat my premium" button, hidden while the form is on screen.
  var cta=document.querySelector('.mcta'),form=document.getElementById('enquire');
  if(cta){
    cta.addEventListener('click',function(){if(window.bmpTrack)bmpTrack('cta_click',{location:'mobile_bar',page_path:location.pathname});});
    if(form&&'IntersectionObserver' in window){
      new IntersectionObserver(function(es){es.forEach(function(e){cta.classList.toggle('off',e.isIntersecting);});},{threshold:0.05}).observe(form);
    }
  }
})();
