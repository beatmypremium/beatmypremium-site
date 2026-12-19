/* Beat My Premium website chat (AI assistant) and booking link. Built 11/12/2026, same pattern as the MyDriveShield chat.
   Talks to the n8n workflow "BMP website chat agent" (webhook bmp-chat), which only explains the process and cover types.
   No advice, prices, savings or insurer names: the workflow filters every reply. Contact details go to the
   BMP lead flow v3 (HubSpot bmp_contact = true, alert to quotes@, chasers) with the consent wording, time and chosen method.
   No licensee name in this file: the privacy link is read from the page footer. */
(function () {
  'use strict';
  if (window.__bmpChat) return; window.__bmpChat = true;
  var CHAT = 'https://layden.app.n8n.cloud/webhook/bmp-chat';
  var LEAD = 'https://layden.app.n8n.cloud/webhook/bmp-quote-lead-v3';
  var BOOK = 'https://calendar.google.com/calendar/appointments/schedules/AcZssZ2E_Zlari6Mq36C6eKWPpR2ykU6TSnFx-yY9sVHqLBf6C7gRjbNqcXj00nF3Du_rsR_L4OqD3BA?gv=true';
  var EMAIL = 'quotes@beatmypremium.com.au';
  var KEY = 'bmp_chat_v1';
  var GREETING = "Hi, I'm Beat My Premium's AI assistant. I can explain how we work and what we can quote on. I give general information only, not advice or prices. For anything about your own cover, I can have a licensed member of our team contact you.";
  var CHIPS = ['How does it work?', 'What can you quote on?', 'What do I need to have ready?', 'Book a call time'];
  var PRODUCTS = ['Business Insurance', 'Public & Product Liability', 'Professional Indemnity', 'Medical and Cosmetic Indemnity', 'Construction Insurance', 'Scaffolding Insurance', 'Truck Insurance', 'Commercial Property Insurance', 'Landlord Insurance', 'Strata Insurance', 'Home and Contents Insurance', 'Fleet Insurance', 'NDIS Provider Insurance', 'Plant and Machinery Insurance', 'Other insurance'];
  var PAGE_PRODUCT = { '/business-insurance/': 0, '/public-liability-insurance/': 1, '/professional-indemnity-insurance/': 2, '/medical-indemnity-insurance/': 3, '/builders-trades-insurance/': 4, '/scaffolding-insurance/': 5, '/truck-insurance/': 6, '/commercial-property-insurance/': 7, '/landlord-insurance/': 8, '/strata-insurance/': 9, '/home-and-contents-insurance/': 10, '/fleet-insurance/': 11, '/ndis-provider-insurance/': 12, '/plant-machinery-insurance/': 13 };
  var CONSENT = 'I ask Beat My Premium to contact me about this enquiry by the method I chose, and I consent to my details and this chat being handled in line with the Privacy Policy. I can unsubscribe from follow-up emails and SMS at any time.';

  function privacyUrl() {
    var a = Array.prototype.filter.call(document.querySelectorAll('a'), function (x) { return /privacy/i.test(x.textContent) && /^https?:/.test(x.href); })[0];
    return a ? a.href : '';
  }
  function load() { try { return JSON.parse(sessionStorage.getItem(KEY)) || null; } catch (e) { return null; } }
  function save() { try { sessionStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {} }
  function sid() { var a = new Uint8Array(9); if (window.crypto && crypto.getRandomValues) crypto.getRandomValues(a); else for (var i = 0; i < 9; i++) a[i] = Math.random() * 256; return 'c' + Array.prototype.map.call(a, function (b) { return ('0' + b.toString(16)).slice(-2); }).join(''); }
  var st = load() || { sid: sid(), msgs: [], open: false, done: false };
  function track(n, p) { try { if (window.bmpTrack) window.bmpTrack(n, p || {}); } catch (e) {} }
  function attribution() { var o = {}; try { ['gclid', 'gbraid', 'wbraid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'].forEach(function (k) { var v = sessionStorage.getItem('bmp_' + k); if (v) o[k] = v; }); } catch (e) {} return o; }

  var F = "Inter,system-ui,-apple-system,'Segoe UI',sans-serif";
  var css = '' +
    '.bmpc-btn{position:fixed;right:18px;bottom:18px;z-index:2147483000;display:flex;align-items:center;gap:8px;background:#0A1C33;color:#fff;border:0;border-radius:999px;padding:13px 18px 13px 15px;font:700 15px/1 ' + F + ';box-shadow:0 10px 28px rgba(10,28,51,.32);cursor:pointer}' +
    '.bmpc-btn:hover{background:#12294a}.bmpc-btn svg{flex:none;color:#F2B13B}.bmpc-btn.bmpc-hide{display:none}' +
    '.bmpc-panel{position:fixed;right:18px;bottom:18px;z-index:2147483001;width:380px;max-width:calc(100vw - 24px);height:600px;max-height:calc(100vh - 36px);background:#FDFBF7;border:1px solid #E9E2D4;border-radius:18px;box-shadow:0 18px 50px rgba(10,28,51,.28);display:none;flex-direction:column;overflow:hidden;font:15px/1.5 ' + F + ';color:#2A3648}' +
    '.bmpc-panel.open{display:flex}' +
    '.bmpc-hd{background:#0A1C33;color:#fff;padding:14px 14px 12px 16px;display:flex;align-items:flex-start;gap:10px}' +
    '.bmpc-hd b{display:block;font:700 16px Fraunces,Georgia,serif}.bmpc-hd small{display:block;font-size:12.5px;opacity:.85;margin-top:2px}' +
    '.bmpc-ai{display:inline-block;background:#E8A020;color:#0A1C33;font:800 11px ' + F + ';border-radius:6px;padding:1px 6px;margin-left:6px;vertical-align:2px}' +
    '.bmpc-x{margin-left:auto;background:none;border:0;color:#fff;font-size:24px;line-height:1;cursor:pointer;padding:2px 4px;opacity:.9}' +
    '.bmpc-note{background:#FBF3E2;border-bottom:1px solid #EFD9AC;padding:8px 14px;font-size:12px;line-height:1.45;color:#6E6754}.bmpc-note a{color:#0A1C33;font-weight:700}' +
    '.bmpc-log{flex:1;overflow-y:auto;padding:14px;display:flex;flex-direction:column;gap:10px}' +
    '.bmpc-m{max-width:88%;padding:10px 12px;border-radius:14px;white-space:pre-wrap;word-wrap:break-word;font-size:14.5px}' +
    '.bmpc-m a{color:inherit;text-decoration:underline;font-weight:700;word-break:break-word}' +
    '.bmpc-a{background:#fff;border:1px solid #E9E2D4;align-self:flex-start;border-bottom-left-radius:4px}' +
    '.bmpc-u{background:#0A1C33;color:#fff;align-self:flex-end;border-bottom-right-radius:4px}' +
    '.bmpc-chips{display:flex;flex-wrap:wrap;gap:6px}' +
    '.bmpc-chip{background:#fff;border:1px solid #EFD9AC;color:#0A1C33;border-radius:999px;padding:6px 11px;font:600 13px ' + F + ';cursor:pointer}.bmpc-chip:hover{background:#FBF3E2}' +
    '.bmpc-typing{align-self:flex-start;color:#6E6754;font-size:13px}' +
    '.bmpc-ft{border-top:1px solid #E9E2D4;padding:10px;display:flex;gap:8px;align-items:flex-end;background:#fff}' +
    '.bmpc-ft textarea{flex:1;resize:none;border:1px solid #E9E2D4;border-radius:10px;padding:9px 10px;font:15px/1.4 ' + F + ';max-height:110px;min-height:40px}' +
    '.bmpc-ft textarea:focus{outline:2px solid #F2B13B;border-color:#F2B13B}' +
    '.bmpc-send{background:linear-gradient(135deg,#F2B13B,#DD9712);color:#0A1C33;border:0;border-radius:10px;padding:0 14px;height:40px;font:800 14px ' + F + ';cursor:pointer}.bmpc-send[disabled]{opacity:.5;cursor:default}' +
    '.bmpc-acts{display:flex;gap:14px;padding:0 14px 10px;background:#FDFBF7}' +
    '.bmpc-link{background:none;border:0;color:#0A1C33;font:700 13px ' + F + ';text-decoration:underline;cursor:pointer;padding:0}' +
    '.bmpc-form{background:#FBF3E2;border:1px solid #EFD9AC;border-radius:12px;padding:12px;display:flex;flex-direction:column;gap:8px;align-self:stretch}' +
    '.bmpc-form b{font-size:14px;color:#0A1C33}' +
    '.bmpc-form input[type=text],.bmpc-form input[type=tel],.bmpc-form input[type=email],.bmpc-form select{border:1px solid #E9E2D4;border-radius:8px;padding:8px 10px;font:14.5px ' + F + ';width:100%;box-sizing:border-box;background:#fff;color:#2A3648}' +
    '.bmpc-form fieldset{border:0;padding:0;margin:0;display:flex;flex-wrap:wrap;gap:4px 12px;font-size:13.5px}.bmpc-form legend{font-size:13px;font-weight:700;color:#0A1C33;margin-bottom:2px}' +
    '.bmpc-form label.bmpc-c{display:flex;gap:8px;font-size:12.5px;line-height:1.45;color:#2A3648;align-items:flex-start}' +
    '.bmpc-form .bmpc-err{color:#B42318;font-size:12.5px}' +
    '.bmpc-form button{background:#0A1C33;color:#fff;border:0;border-radius:8px;padding:10px;font:800 14px ' + F + ';cursor:pointer}' +
    '@media (max-width:520px){.bmpc-panel{right:0;bottom:0;width:100vw;max-width:100vw;height:100%;max-height:100%;border-radius:0}.bmpc-btn{right:12px;bottom:12px;padding:12px 14px}.bmpc-btn span{display:none}}' +
    '@media (max-width:980px){.bmpc-btn.bmpc-up{bottom:80px}}' +
    '@media print{.bmpc-btn,.bmpc-panel{display:none!important}}';
  var styleEl = document.createElement('style'); styleEl.textContent = css; document.head.appendChild(styleEl);

  var ICON = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3h11A2.5 2.5 0 0 1 20 5.5v8a2.5 2.5 0 0 1-2.5 2.5H10l-4.2 3.6c-.5.4-1.3.1-1.3-.6V16A2.5 2.5 0 0 1 4 13.5v-8Z" fill="currentColor"/></svg>';
  var btn = document.createElement('button');
  btn.type = 'button'; btn.className = 'bmpc-btn' + (document.querySelector('.mcta') ? ' bmpc-up' : ''); btn.setAttribute('aria-label', 'Open chat: ask a question');
  btn.innerHTML = ICON + '<span>Ask a question</span>';
  var panel = document.createElement('div');
  panel.className = 'bmpc-panel'; panel.setAttribute('role', 'dialog'); panel.setAttribute('aria-label', 'Beat My Premium AI assistant chat');
  var pv = privacyUrl();
  panel.innerHTML =
    '<div class="bmpc-hd"><div><b>Beat My Premium<span class="bmpc-ai">AI</span></b><small>AI assistant. General information only, not advice.</small></div><button type="button" class="bmpc-x" aria-label="Close chat">&times;</button></div>' +
    '<div class="bmpc-note">You are chatting with an AI system. It cannot give advice, prices or quotes; a licensed person does that. Please don\'t share card, bank or health details. Chats you send with your details are kept with your enquiry.' + (pv ? ' <a href="' + pv + '" target="_blank" rel="noopener">Privacy</a>' : '') + '</div>' +
    '<div class="bmpc-log" aria-live="polite"></div>' +
    '<div class="bmpc-acts"><button type="button" class="bmpc-link" data-act="person">Talk to a person</button><a class="bmpc-link" data-act="book" href="' + BOOK + '" target="_blank" rel="noopener">Book a call time</a></div>' +
    '<div class="bmpc-ft"><textarea rows="1" maxlength="1000" placeholder="Type your question" aria-label="Your message"></textarea><button type="button" class="bmpc-send">Send</button></div>';

  var log = panel.querySelector('.bmpc-log'), ta = panel.querySelector('textarea'), send = panel.querySelector('.bmpc-send');
  var busy = false;

  function esc(t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function linkify(t) {
    return esc(t).replace(/(https?:\/\/[^\s<]+[^\s<.,;:!?)\]'"])|(\s|^|\()(\/[a-z-]+-insurance\/|\/insurance\/)/g, function (m, url, pre, path) {
      if (url) return '<a href="' + url + '" target="_blank" rel="noopener">' + url + '</a>';
      return pre + '<a href="' + path + '">' + path + '</a>';
    }).replace(/\b((?:quotes|info)@beatmypremium\.com\.au)\b/g, '<a href="mailto:$1">$1</a>');
  }
  function bubble(role, text) {
    var d = document.createElement('div'); d.className = 'bmpc-m ' + (role === 'user' ? 'bmpc-u' : 'bmpc-a');
    d.innerHTML = role === 'user' ? esc(text) : linkify(text); log.appendChild(d); return d;
  }
  var DONE = 'Thanks. A member of our team will contact you within one business day by the method you chose. You can also book a call time with the link below.';
  function render() {
    log.innerHTML = ''; bubble('assistant', GREETING);
    if (!st.msgs.length) {
      var c = document.createElement('div'); c.className = 'bmpc-chips';
      CHIPS.forEach(function (q) { var b = document.createElement('button'); b.type = 'button'; b.className = 'bmpc-chip'; b.textContent = q; b.onclick = function () { if (q === 'Book a call time') { book(); } else ask(q); }; c.appendChild(b); });
      log.appendChild(c);
    }
    st.msgs.forEach(function (m) { bubble(m.role, m.content); });
    if (st.showForm && !st.done) showForm(st.formReason || '');
    if (st.done) bubble('assistant', DONE);
    scroll();
  }
  function scroll() { log.scrollTop = log.scrollHeight; }
  function openPanel(focus) {
    panel.classList.add('open'); btn.classList.add('bmpc-hide'); st.open = true; save();
    if (focus !== false) { setTimeout(function () { ta.focus(); }, 30); track('chat_open', { page_path: location.pathname }); }
    scroll();
  }
  function closePanel() { panel.classList.remove('open'); btn.classList.remove('bmpc-hide'); st.open = false; save(); btn.focus(); }
  function book() { track('booking_click', { page_path: location.pathname }); window.open(BOOK, '_blank', 'noopener'); }
  btn.onclick = function () { openPanel(true); };
  panel.querySelector('.bmpc-x').onclick = closePanel;
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && panel.classList.contains('open')) closePanel(); });
  panel.querySelector('[data-act=person]').onclick = function () { showForm('Asked to talk to a person'); };
  panel.querySelector('[data-act=book]').onclick = function () { track('booking_click', { page_path: location.pathname }); };
  send.onclick = function () { ask(ta.value); };
  ta.addEventListener('keydown', function (e) { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); ask(ta.value); } });
  ta.addEventListener('input', function () { ta.style.height = 'auto'; ta.style.height = Math.min(110, ta.scrollHeight) + 'px'; });

  function post(url, body) {
    return fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json().catch(function () { return {}; }); });
  }
  function ask(text) {
    text = String(text || '').trim(); if (!text || busy) return;
    text = text.replace(/\b(?:\d[ -]?){13,19}\b/g, '[number removed]');
    ta.value = ''; ta.style.height = 'auto';
    var chips = log.querySelector('.bmpc-chips'); if (chips) chips.remove();
    st.msgs.push({ role: 'user', content: text }); save(); bubble('user', text); scroll();
    busy = true; send.disabled = true;
    var typing = document.createElement('div'); typing.className = 'bmpc-typing'; typing.textContent = 'Assistant is typing…'; log.appendChild(typing); scroll();
    track('chat_message', { n: st.msgs.length });
    post(CHAT, { sessionId: st.sid, page: location.pathname, messages: st.msgs.slice(-16) })
      .then(function (r) {
        var reply = (r && r.reply) || ('Sorry, I could not answer that. Please leave your details below or email ' + EMAIL + '.');
        st.msgs.push({ role: 'assistant', content: reply }); save(); typing.remove(); bubble('assistant', reply);
        if (r && r.handover) { st.formReason = r.reason || 'Handover'; showForm(st.formReason); }
      })
      .catch(function () {
        typing.remove();
        bubble('assistant', 'Sorry, the chat is not available right now. You can leave your details below, book a call time, or email ' + EMAIL + '.');
        showForm('Chat unavailable');
      })
      .then(function () { busy = false; send.disabled = false; scroll(); });
  }
  function showForm(reason) {
    if (st.done) return; st.showForm = true; st.formReason = reason; save();
    var old = log.querySelector('.bmpc-form'); if (old) { old.scrollIntoView({ block: 'nearest' }); return; }
    var f = document.createElement('form'); f.className = 'bmpc-form'; f.noValidate = true;
    var pi = PAGE_PRODUCT[location.pathname];
    f.innerHTML = '<b>Have a licensed team member contact you</b>' +
      '<input type="text" name="name" placeholder="Your full name" autocomplete="name" maxlength="80" aria-label="Your full name">' +
      '<input type="email" name="email" placeholder="Email" autocomplete="email" maxlength="120" aria-label="Email">' +
      '<input type="tel" name="phone" placeholder="Mobile or phone" autocomplete="tel" maxlength="30" aria-label="Phone">' +
      '<select name="product" aria-label="Type of cover"><option value="">Type of cover…</option>' + PRODUCTS.map(function (p, i) { return '<option' + (i === pi ? ' selected' : '') + '>' + esc(p) + '</option>'; }).join('') + '</select>' +
      '<fieldset><legend>How should we contact you?</legend><label><input type="radio" name="method" value="Phone call"> Phone call</label><label><input type="radio" name="method" value="Email"> Email</label><label><input type="radio" name="method" value="SMS"> SMS</label></fieldset>' +
      '<label class="bmpc-c"><input type="checkbox" name="consent"> <span class="bmpc-ct">' + esc(CONSENT) + '</span></label>' +
      '<input type="text" name="website" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">' +
      '<div class="bmpc-err" role="alert"></div><button type="submit">Send my details</button>';
    f.onsubmit = function (e) {
      e.preventDefault();
      var v = function (n) { return (f.elements[n].value || '').trim(); };
      var err = f.querySelector('.bmpc-err'); err.textContent = '';
      var name = v('name'), email = v('email'), phone = v('phone').replace(/[\s\-()]/g, ''), m = f.querySelector('input[name=method]:checked');
      if (v('website')) return;
      if (name.split(/\s+/).length < 2) { err.textContent = 'Please enter your first and last name.'; return; }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { err.textContent = 'Please check your email address.'; return; }
      if (!/^(\+?61|0)[2-478]\d{8}$/.test(phone)) { err.textContent = 'Please enter a valid Australian phone number, e.g. 0412 345 678.'; return; }
      if (!v('product')) { err.textContent = 'Please choose the type of cover.'; return; }
      if (!m) { err.textContent = 'Please choose how you would like us to contact you.'; return; }
      if (!f.elements.consent.checked) { err.textContent = 'Please tick the box so we can contact you.'; return; }
      var b = f.querySelector('button'); b.disabled = true; b.textContent = 'Sending…';
      var parts = name.split(/\s+/), now = new Date().toISOString();
      var transcript = st.msgs.slice(-16).map(function (x) { return (x.role === 'user' ? 'Visitor: ' : 'AI assistant: ') + x.content; }).join('\n');
      var payload = { firstName: parts.shift(), lastName: parts.join(' '), email: email, phone: v('phone'), company: '', productType: v('product'), currentPremium: '',
        message: ('Website chat (' + (st.formReason || 'contact request') + ')' + (transcript ? '\n\n' + transcript : '')).slice(0, 4900),
        postcode: '', renewalDate: '', contactMethod: m.value,
        consent: { given: true, text: CONSENT, at: now, page: location.pathname + ' (chat)' },
        submittedAt: now, source: 'beatmypremium-chat', page: location.pathname, attribution: attribution(), files: [] };
      post(LEAD, payload)
        .then(function () { st.done = true; st.showForm = false; save(); f.remove(); track('quote_request', { product: payload.productType, page_path: location.pathname, method: 'chat' }); bubble('assistant', DONE); scroll(); })
        .catch(function () { b.disabled = false; b.textContent = 'Send my details'; err.innerHTML = 'Sorry, that did not send. Please email <a href="mailto:' + EMAIL + '">' + EMAIL + '</a> or book a call time.'; });
    };
    log.appendChild(f); scroll();
  }

  function mount() { document.body.appendChild(btn); document.body.appendChild(panel); render(); if (st.open) openPanel(false); }
  if (document.body) mount(); else document.addEventListener('DOMContentLoaded', mount);
})();
