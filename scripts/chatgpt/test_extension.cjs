// Run from the repository root with jsdom available. No external requests.
const { JSDOM } = require('jsdom');
const fs = require('node:fs');
const assert = require('node:assert/strict');
const read = (file) => fs.readFileSync(file, 'utf8');
const tick = (ms = 15) => new Promise((resolve) => setTimeout(resolve, ms));
const source = 'The attacker tampered with the logs to prevent disclosure of the security breach at the office.';
const term = {form: 'tampered with', lemma: 'tamper with', meaning: 'manipulować', topic: 'IT'};
const sample = {ok: true, language: 'en', translation: 'Ktoś zmodyfikował logi.', terms: [term]};
const data = {settings: {translator: 'chatgpt', targetLang: 'pl'}};
const requests = [];
const listener = {addListener() {}};
let respond, changed;
const browser = {
  action: {onClicked: listener}, alarms: {onAlarm: listener},
  storage: {
    onChanged: {addListener(fn) {changed = fn;}},
    local: {
      async get(k) {return k ? {[k]: structuredClone(data[k])} : structuredClone(data);},
      async set(obj) {
        const changes = {};
        for (const [k,v] of Object.entries(obj)) {
          changes[k] = {oldValue: data[k], newValue: v};
          data[k] = structuredClone(v);
        }
        changed(changes, 'local');
      },
    },
  },
  runtime: {
    onInstalled: listener, onStartup: listener, onMessage: {addListener(fn) { respond = fn; }},
    async sendMessage(m) {if (m.type !== 'upgrade-words') return respond(m);},
    async sendNativeMessage(name, m) {
      assert.equal(name, 'org.wover.chatgpt');
      assert.deepEqual(Object.keys(m).sort(), ['focus', 'source', 'target', 'text']);
      requests.push(m);
      if (m.text === 'fail') throw Error('offline');
      if (m.focus) return {...sample, terms: [{form:'logs',lemma:'log',meaning:'dziennik',topic:'IT'}]};
      return sample;
    },
  },
};
async function test() {
  const bg = new JSDOM('', {runScripts:'outside-only'}).window;
  bg.browser = browser;
  bg.eval(read('common.js'));
  bg.eval(read('background.js'));
  const win = new JSDOM('<html lang="en"><p></p></html>', {
    url:'https://example.org/article?key=private#info', runScripts:'outside-only',
  }).window;
  const doc = win.document;
  win.browser = browser;
  const handlers = {};
  const register = win.addEventListener.bind(win);
  win.addEventListener = (name, fn, ...args) => {handlers[name] = fn;register(name,fn,...args);};
  const attach = win.HTMLElement.prototype.attachShadow;
  let shadow;
  win.HTMLElement.prototype.attachShadow = function (opts) {return shadow = attach.call(this, opts);};
  const rect = {width:100, height:20, left:5, right:105, top:15, bottom:35};
  win.Range.prototype.getBoundingClientRect = () => rect;
  win.Range.prototype.getClientRects = () => [rect];
  doc.elementFromPoint = () => doc.querySelector('p');
  win.eval(read('common.js'));
  win.eval(read('content.js'));
  await tick();
  const select = async (text) => {
    const p = doc.querySelector('p');
    p.textContent = text;
    const r = doc.createRange();
    r.selectNodeContents(p);
    win.getSelection().removeAllRanges();
    win.getSelection().addRange(r);
    handlers.mousemove({isTrusted:true,clientX:25,clientY:20});
    handlers.keydown({isTrusted:true,key:'Control'});
    await tick(240);
    handlers.keyup({isTrusted:true,key:'Control'});
  };
  await select(source);
  assert.equal(requests[0].text, source);
  assert.equal(requests[0].target,'pl');
  assert.equal(shadow.querySelector('.ai-tr').textContent,sample.translation);
  assert(!shadow.textContent.includes('+ Add to my'));
  assert.equal(Object.keys(data).length,1);
  shadow.querySelector('.ai-star').click();
  await tick();
  const key = 'w:en:tamper with';
  assert.deepEqual(Object.keys(data),['settings',key]);
  assert.equal(data[key].translation,'manipulować');
  assert.equal(data[key].context.sentence,source);
  assert.equal(data[key].context.url,'https://example.org/article');
  assert.equal(data[key].context.form,'tampered with');
  assert.equal(data[key].context.translation,sample.translation);
  [...shadow.querySelectorAll('.ai-token')].find((t) => t.textContent==='logs').click();
  await tick();
  assert.equal(shadow.querySelector('.ai-term strong').textContent,'log');
  assert.equal(Object.keys(data).length,2);
  data[key].reviews = 11;
  const second = 'They tampered with the logs.';
  await select(second);
  shadow.querySelector('.ai-star').click();
  await tick();
  assert.equal(data[key].examples[0].sentence,second);
  assert.equal(data[key].reviews,11);
  await select(second);
  shadow.querySelector('.ai-star').click();
  await tick();
  assert.equal(data[key].examples.length,1);
  assert.equal(requests.length,3);
  assert.equal((await respond({type:'translate',text:'fail',lang:'en'})).ok,false);
  assert.equal((await respond({type:'translate',text:'test',lang:'en'})).provider,'ChatGPT');
  data.settings.translator = 'auto';
  const n = requests.length;
  assert.equal((await respond({type:'chatgpt-sentence',text:source,lang:'en'})).ok,false);
  assert.equal(requests.length,n);
  bg.close();
  win.close();
  console.log('OK: selection, native payload, opt-in, stars, focus, deduplication, review history, cache and errors');
}
test().catch((e) => {console.error(e);process.exitCode=1;});
