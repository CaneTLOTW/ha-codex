import assert from 'node:assert/strict';
import {chromium, firefox, webkit, devices} from 'playwright';

const url = process.env.TEST_TTYD_URL || 'http://127.0.0.1:17681/';
const terminalText = () => {
    const buffer = window.term.buffer.active;
    return Array.from({length:buffer.length}, (_, i) => buffer.getLine(i)?.translateToString(true) || '').join('\n');
};

async function run(engine, name, touch = false) {
    const browser = await engine.launch({headless:true});
    try {
        const profile = engine === webkit ? devices['iPhone 13'] : devices['Pixel 7'];
        const context = await browser.newContext(touch ? {...profile,locale:'de-DE'} : {viewport:{width:1280,height:800},locale:'de-DE'});
        const page = await context.newPage();
        page.on('pageerror', error => console.error(name + ' page error: ' + error.message));
        // Install the speech double in the page world before app initialization.
        // The fixture only emits speech events; the app must update the transcript.
        await page.addInitScript(() => {
            try { Object.defineProperty(navigator,'clipboard',{value:undefined,configurable:true}); } catch {}
            const fixture = {created:0,started:0,stopped:0,aborted:0,instance:null};
            class FakeRecognition {
                constructor() { fixture.created++; fixture.instance = this; }
                start() { fixture.started++; }
                stop() { fixture.stopped++; setTimeout(()=>this.onend?.(),0); }
                abort() { fixture.aborted++; }
            }
            fixture.emit = (text, isFinal = true) => {
                if (typeof fixture.instance?.onresult !== 'function') throw new Error('Missing speech result handler');
                fixture.instance.onresult({results:[Object.assign([{transcript:text}], {isFinal})]});
            };
            fixture.deny = () => {
                if (typeof fixture.instance?.onerror !== 'function') throw new Error('Missing speech error handler');
                fixture.instance.onerror({error:'not-allowed'});
            };
            Object.defineProperty(window,'__codexVoiceFixture',{value:fixture});
            Object.defineProperty(window,'SpeechRecognition',{value:FakeRecognition,configurable:true,writable:true});
            Object.defineProperty(window,'webkitSpeechRecognition',{value:FakeRecognition,configurable:true,writable:true});
        });
        await page.goto(url);
        await page.waitForFunction(() => window.term?.buffer?.active?.length > 0);
        await page.waitForFunction(() => {
            const b = window.term.buffer.active;
            return Array.from({length:b.length},(_,i)=>b.getLine(i)?.translateToString(true)||'').some(s=>s.includes('fixture-ready'));
        });
        const capabilities = await page.evaluate(() => ({
            ua: navigator.userAgent, platform: navigator.platform,
            maxTouchPoints: navigator.maxTouchPoints ?? null,
            touchEvents: 'ontouchstart' in window,
            coarse: matchMedia('(hover: none) and (pointer: coarse)').matches,
            viewport: [innerWidth, innerHeight],
            controls: document.querySelectorAll('.mobile-keys').length
        }));
        console.log(name + ' capabilities: ' + JSON.stringify(capabilities));
        assert.equal(capabilities.controls, touch ? 1 : 0, 'mobile controls must match device profile');
        if (touch) await page.locator('.mobile-keys').waitFor({state:'visible'});
        assert.equal(await page.locator('.codex-workspace-tools').count(),0);
        const bottom = page.locator(touch ? '.mobile-keys' : '.codex-upload-toolbar');
        await bottom.getByRole('button',{name:'Voice',exact:true}).waitFor({state:'visible'});
        await bottom.getByRole('button',{name:'Files',exact:true}).waitFor({state:'visible'});
        assert.equal(await page.getByRole('button',{name:'Voice',exact:true}).count(),1);
        assert.equal(await page.getByRole('button',{name:'Copy',exact:true}).count(),0);
        assert.equal(await page.getByRole('button',{name:'Paste',exact:true}).count(),0);
        if (touch) {
            assert.equal(await bottom.locator('button').count(),18,'retain all 16 technical keys plus Voice and Files');
            const voice = await bottom.getByRole('button',{name:'Voice',exact:true}).evaluate(el=>({column:getComputedStyle(el).gridColumnStart,row:getComputedStyle(el).gridRowStart}));
            assert.deepEqual(voice,{column:'9',row:'1'});
        } else {
            assert.equal(await page.locator('.codex-upload-toolbar').count(),1);
            // Fixture intentionally disables direct upload; Voice must remain reachable.
            assert.equal(await page.getByRole('button',{name:/Upload/}).count(),0);
        }
        const files = page.getByRole('button',{name:'Files',exact:true});
        await files.click();
        await page.getByRole('button',{name:/fixture/}).click();
        await page.getByRole('button',{name:/card\.js/}).click();
        const preview = page.getByRole('textbox',{name:'File preview'});
        await preview.waitFor();
        assert.equal(await preview.inputValue(), 'export const value = 43;\n');
        assert.equal(await page.getByRole('button',{name:/secrets\.yaml/}).count(),0);
        await page.getByRole('button',{name:'Git diff',exact:true}).click();
        await page.waitForFunction(()=>document.querySelector('textarea[aria-label="File preview"]')?.value.includes('+export const value = 43;'));
        assert.match(await preview.inputValue(), /-export const value = 42;/);
        await page.getByRole('button',{name:'Close',exact:true}).click();
        // Simulate the application's HTTP capability check, not browser permission.
        await page.evaluate(() => {
            Object.defineProperty(window,'isSecureContext',{value:false,configurable:true});
        });
        await bottom.getByRole('button',{name:'Voice',exact:true}).click();
        const dialog = page.getByRole('dialog',{name:'Voice input'});
        const startRecording = dialog.getByRole('button',{name:'Start recording',exact:true});
        const status = dialog.getByRole('status');
        const transcript = dialog.getByRole('textbox',{name:'Clipboard text'});
        const language = dialog.getByRole('combobox',{name:'Language'});
        assert.equal(await language.inputValue(),'de-DE');
        assert.ok(await language.isDisabled());
        const diagnostic = await page.evaluate(() => ({
            secure:window.isSecureContext, speech:typeof window.SpeechRecognition,
            created:window.__codexVoiceFixture.created,started:window.__codexVoiceFixture.started,
            language:window.__codexVoiceFixture.instance?.lang,
            status:document.querySelector('[aria-label="Voice input"] [role="status"]')?.textContent,
        }));
        console.log(name + ' voice start: ' + JSON.stringify(diagnostic));
        assert.equal(diagnostic.secure,false);
        assert.equal(diagnostic.created,1,'application must construct the injected speech recognizer');
        assert.equal(diagnostic.started,1,'application must start the injected speech recognizer');
        assert.equal(diagnostic.language,'de-DE');
        assert.match(diagnostic.status || '',/Listening/);
        // Deliver results after Start has rendered, matching asynchronous Web Speech events.
        await page.evaluate(()=>window.__codexVoiceFixture.emit('VOICE-TEST'));
        await page.waitForFunction(()=>document.querySelector('textarea[aria-label="Clipboard text"]')?.value==='VOICE-TEST',null,{timeout:5000});
        await page.evaluate(()=>window.__codexVoiceFixture.emit('VOICE-TEST revised'));
        await page.waitForFunction(()=>document.querySelector('textarea[aria-label="Clipboard text"]')?.value==='VOICE-TEST revised',null,{timeout:5000});
        await dialog.getByRole('button',{name:'Nur stoppen',exact:true}).click();
        await page.waitForFunction(()=>document.querySelector('[aria-label="Voice input"] [role="status"]')?.textContent.includes('Recording ended'),null,{timeout:5000});
        assert.equal(await transcript.inputValue(),'VOICE-TEST revised');
        assert.ok(await transcript.isEditable());
        await dialog.getByRole('button',{name:'Close',exact:true}).click();
        // Intercept input locally. No synthetic speech should reach an actual shell.
        await page.evaluate(() => {
            const original = WebSocket.prototype.send;
            window.__voiceWrites = [];
            window.__restoreSocket = () => { WebSocket.prototype.send = original; };
            WebSocket.prototype.send = function(data) {
                if (data instanceof Uint8Array && data[0] === 48) {
                    window.__voiceWrites.push(new TextDecoder().decode(data.slice(1)));
                    return;
                }
                return original.call(this,data);
            };
            window.term.write('\x1b[?2004h');
        });
        await page.waitForFunction(()=>window.term.modes.bracketedPasteMode);
        await bottom.getByRole('button',{name:'Voice',exact:true}).click();
        await page.evaluate(()=>{
            const f = window.__codexVoiceFixture;
            f.emit('draft',false);
            f.instance.stop = () => setTimeout(()=>{ f.emit('final'); f.instance.onend?.(); },20);
        });
        await dialog.getByRole('button',{name:'Beenden und senden'}).click();
        await dialog.waitFor({state:'hidden',timeout:5000});
        assert.deepEqual(await page.evaluate(()=>window.__voiceWrites),['\x1b[200~final\x1b[201~','\r']);
        await bottom.getByRole('button',{name:'Voice',exact:true}).click();
        await page.evaluate(()=>window.__codexVoiceFixture.emit('unfinished',false));
        await dialog.getByRole('button',{name:'Beenden und senden'}).click();
        await language.selectOption('en-GB',{timeout:5000});
        assert.equal(await transcript.inputValue(),'unfinished');
        assert.equal(await page.evaluate(()=>window.__voiceWrites.length),2);
        await page.evaluate(()=>window.__restoreSocket());
        await dialog.getByRole('button',{name:'Close',exact:true}).click();
        // Permission denied must be an explicit, recoverable error.
        await bottom.getByRole('button',{name:'Voice',exact:true}).click();
        assert.equal(await page.evaluate(()=>window.__codexVoiceFixture.instance.lang),'en-GB');
        await page.evaluate(()=>window.__codexVoiceFixture.deny());
        await page.waitForFunction(()=>document.querySelector('[aria-label="Voice input"] [role="status"]')?.textContent.includes('Microphone permission denied'),null,{timeout:5000});
        assert.ok(await startRecording.isEnabled());
        await dialog.getByRole('button',{name:'Close',exact:true}).click();
        await page.evaluate(() => {
            Object.defineProperty(window,'SpeechRecognition',{value:undefined,configurable:true});
            Object.defineProperty(window,'webkitSpeechRecognition',{value:undefined,configurable:true});
        });
        await bottom.getByRole('button',{name:'Voice',exact:true}).click();
        assert.ok(await startRecording.isEnabled());
        await startRecording.click();
        assert.match(await status.textContent(),/unavailable on this HTTP origin/);
        await dialog.getByRole('button',{name:'Close',exact:true}).click();
        if (touch) {
            const before = await page.evaluate(()=>window.term.buffer.active.viewportY);
            assert.ok(before>0);
            await page.evaluate(()=>{
                const el = document.querySelector('.terminal-viewport');
                const gesture = (type,y) => {
                    const ev = new Event(type,{bubbles:true,cancelable:true});
                    Object.defineProperty(ev,'touches',{value:type==='touchend'?[]:[{clientX:40,clientY:y}]});
                    el.dispatchEvent(ev);
                };
                gesture('touchstart',100);
                gesture('touchmove',260);
                gesture('touchend',260);
            });
            await page.waitForFunction(before=>window.term.buffer.active.viewportY<before,before);
            assert.equal(await page.locator('.mobile-keys').count(),1);
        } else {
            // Voice manual/OS dictation fallback: explicit insertion never executes a command.
            await page.getByRole('button',{name:'Voice',exact:true}).click();
            await page.getByRole('textbox',{name:'Clipboard text'}).fill('printf "%s%s\\n" "RUN-" "OK"');
            await page.getByRole('button',{name:'Insert without Enter',exact:true}).click();
            await page.waitForFunction(()=>{
                const b=window.term.buffer.active;
                return Array.from({length:b.length},(_,i)=>b.getLine(i)?.translateToString(true)||'').join('\n').includes('RUN-');
            });
            assert.ok(!(await page.evaluate(terminalText)).split('\n').some(line=>line.trim()==='RUN-OK'));
            await page.keyboard.press('Enter');
            await page.waitForFunction(()=>{
                const b=window.term.buffer.active;
                return Array.from({length:b.length},(_,i)=>b.getLine(i)?.translateToString(true)||'').some(s=>s.trim()==='RUN-OK');
            });
        }
        await context.close();
        console.log('PASS '+name);
    } finally { await browser.close(); }
}

const failures = [];
for (const [engine,name,touch] of [
    [chromium,'Chromium desktop',false], [firefox,'Firefox desktop',false],
    [webkit,'WebKit desktop',false], [chromium,'Chromium touch viewport',true],
    [webkit,'WebKit touch viewport',true]
]) {
    try { await run(engine,name,touch); }
    catch (error) {
        console.error('FAIL '+name, error);
        failures.push(name);
    }
}
assert.deepEqual(failures, [], 'all five browser profiles must pass');
