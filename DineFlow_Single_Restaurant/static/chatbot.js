let S = {};

function openChat() {
  overlay.classList.add('open');
  // Always start a clean conversation whenever the chatbot is opened.
  start(true);
}
function closeChat() { overlay.classList.remove('open'); }
function add(t, c, html = false) {
  const e = document.createElement('div');
  e.className = 'msg ' + c;
  if (html) e.innerHTML = t; else e.textContent = t;
  msgs.appendChild(e);
  msgs.scrollTop = msgs.scrollHeight;
}
function bot(t, h = false) { add(t, 'bot', h); }
function user(t) { add(t, 'user'); }
function input(x) { document.getElementById('input').innerHTML = x; }
function qs(a) {
  input('<div class="quickgrid">' + a.map(x => `<button class="quick" onclick="${x[1]}">${x[0]}</button>`).join('') + '</div>');
}
function start(clear = false) {
  if (clear) {
    msgs.innerHTML = '';
    input('');
  }
  S = {};
  bot('Welcome to DineFlow Restaurant! Would you like to book a table?');
  qs([
    ['🍽️ Yes, Book a Table', 'book()'],
    ['❌ Cancel Reservation', 'cancel()'],
    ['📋 Find My Reservation', 'find()']
  ]);
}
function book() {
  user('Book a Table');
  S = {};
  bot('What name should I put on the reservation?');
  input('<div class="row"><input id="n" class="field" placeholder="Your full name" autocomplete="name"><button class="send" onclick="nameStep()">Next</button></div>');
  document.getElementById('n').focus();
}
function nameStep() {
  const el = document.getElementById('n');
  if (!el || !el.value.trim()) { bot('Please enter your name to continue.'); return; }
  S.name = el.value.trim();
  user(S.name);
  bot('Please enter your phone number.');
  input('<div class="row"><input id="p" class="field" type="tel" placeholder="Phone number" autocomplete="tel"><button class="send" onclick="phoneStep()">Next</button></div>');
  document.getElementById('p').focus();
}
function phoneStep() {
  const el = document.getElementById('p');
  const phone = el ? el.value.trim() : '';
  if (!phone || phone.replace(/\D/g, '').length < 7) { bot('Please enter a valid phone number.'); return; }
  S.phone = phone;
  user(S.phone);
  bot('What date would you like to reserve your table?');
  const today = new Date();
  const minDate = new Date(today.getTime() - today.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  input(`<div class="row"><input id="d" class="field" type="date" min="${minDate}" value="${minDate}"><button class="send" onclick="dateStep()">Next</button></div>`);
}
function dateStep() {
  const el = document.getElementById('d');
  if (!el || !el.value) { bot('Please choose a reservation date.'); return; }
  if (el.value < el.min) { bot('Please choose today or a future date.'); return; }
  S.date = el.value;
  user(S.date);
  bot('What time would you like?');
  input('<div class="row"><input id="t" class="field" type="time" value="19:00"><button class="send" onclick="timeStep()">Next</button></div>');
}
function timeStep() {
  const el = document.getElementById('t');
  if (!el || !el.value) { bot('Please choose a reservation time.'); return; }
  S.time = el.value;
  user(S.time);
  bot('How many guests will be joining you? (1–20)');
  input('<div class="row"><input id="g" class="field" type="number" min="1" max="20" value="2"><button class="send" onclick="guests()">Next</button></div>');
}
function guests() {
  const el = document.getElementById('g');
  const v = el ? Number(el.value) : 0;
  if (!Number.isInteger(v) || v < 1 || v > 20) { bot('Please enter a number of guests from 1 to 20.'); return; }
  S.guests = v;
  user(String(v) + ' guest(s)');
  bot('Here is your reservation summary. Please confirm the details.');
  bot(`<div class="card"><b>Reservation Summary</b><span>🍽️ DineFlow Restaurant</span><span>👤 ${esc(S.name)}</span><span>📞 ${esc(S.phone)}</span><span>📅 ${esc(S.date)} · ${esc(S.time)}</span><span>👥 ${esc(S.guests)} guest(s)</span></div>`, true);
  input('<div class="quickgrid"><button class="quick" onclick="save()">✓ Confirm Booking</button><button class="quick" onclick="book()">Edit Details</button><button class="quick" onclick="start(true)">Start Over</button></div>');
}
async function save() {
  user('Confirm Booking');
  input('');
  try {
    const r = await fetch('/api/book', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(S)});
    const d = await r.json();
    if (!d.ok) {
      bot('⚠️ ' + (d.message || 'Booking could not be completed.'));
      qs([['Try Again', 'book()'], ['Main Menu', 'start(true)']]);
      return;
    }
    bot(`✅ <b>Table reserved successfully!</b><div class="card"><b>DineFlow Restaurant</b><span>${esc(d.booking.date)} · ${esc(d.booking.time)}</span><span>${esc(d.booking.guests)} guest(s)</span><span>Booking code: <b>${esc(d.booking.booking_code)}</b></span></div>`, true);
    bot('🙏 Thank you for booking with our restaurant! We look forward to welcoming you.');
    bot('You can close this chat now. Open the chatbot again whenever you need a new booking.');
    qs([['Book Another Table', 'start(true)'], ['❌ Cancel Reservation', 'cancel()'], ['📋 Find My Reservation', 'find()']]);
    // Clear booking form state so the next session cannot accidentally reuse it.
    S = {};
  } catch (err) {
    bot('⚠️ Could not contact the booking server. Please check that Flask is running and try again.');
    qs([['Try Again', 'book()'], ['Main Menu', 'start(true)']]);
  }
}
function cancel() {
  user('Cancel Reservation');
  bot('Please enter your booking code.');
  input('<div class="row"><input id="c" class="field" placeholder="DF-XXXXXXXX"><button class="send" onclick="cancelFind()">Find</button></div>');
}
async function cancelFind() {
  const el = document.getElementById('c');
  const code = el ? el.value.trim().toUpperCase() : '';
  if (!code) return;
  user(code); input('');
  const r = await fetch('/api/reservation/' + encodeURIComponent(code));
  const d = await r.json();
  if (!d.ok) { bot('⚠️ ' + d.message); qs([['Try Again', 'cancel()'], ['Main Menu', 'start(true)']]); return; }
  S.cancel = {code, phone: d.booking.phone};
  bot(`<div class="card"><b>Cancel this reservation?</b><span>🍽️ DineFlow Restaurant</span><span>📅 ${esc(d.booking.date)} · ${esc(d.booking.time)}</span><span>👥 ${esc(d.booking.guests)} guest(s)</span></div>`, true);
  qs([['Yes, Cancel', 'cancelDo()'], ['Keep Reservation', 'start(true)']]);
}
async function cancelDo() {
  user('Yes, Cancel');
  const r = await fetch('/api/cancel', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({booking_code: S.cancel.code, phone: S.cancel.phone})});
  const d = await r.json();
  bot((d.ok ? '✅ ' : '⚠️ ') + d.message);
  qs([['Book a Table', 'book()'], ['Main Menu', 'start(true)']]);
}
function find() {
  user('Find My Reservation');
  bot('Enter your booking code.');
  input('<div class="row"><input id="f" class="field" placeholder="DF-XXXXXXXX"><button class="send" onclick="findDo()">Find</button></div>');
}
async function findDo() {
  const el = document.getElementById('f');
  const code = el ? el.value.trim().toUpperCase() : '';
  if (!code) return;
  user(code);
  const r = await fetch('/api/reservation/' + encodeURIComponent(code));
  const d = await r.json();
  if (!d.ok) { bot('⚠️ ' + d.message); return; }
  bot(`<div class="card"><b>DineFlow Restaurant</b><span>${esc(d.booking.date)} · ${esc(d.booking.time)}</span><span>${esc(d.booking.guests)} guest(s)</span><span>Code: ${esc(d.booking.booking_code)}</span></div>`, true);
  qs([['❌ Cancel Reservation', 'cancel()'], ['Main Menu', 'start(true)']]);
}
function esc(s) {
  return String(s == null ? '' : s).replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
}
