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
        const context = await browser.newContext(touch ? {...profile} : {viewport:{width:1280,height:800}});
        const page = await context.newPage();
        // Exercise the documented fallback without reading the runner clipboard.
        await page.addInitScript(() => {
            try { Object.defineProperty(navigator,'clipboard',{value:undefined,configurable:true}); } catch {}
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
        // Simulate an HTTP origin where a browser exposes speech recognition.
        // This verifies our capability gate, not physical microphone access.
        await page.evaluate(() => {
            Object.defineProperty(window,'isSecureContext',{value:false,configurable:true});
            const FakeRecognition = class {
                start() { this.onresult?.({results:[[{transcript:'VOICE-TEST'}]]}); }
                stop() { this.onend?.(); }
                abort() {}
            };
            Object.defineProperty(window,'SpeechRecognition',{value:FakeRecognition,configurable:true});
        });
        await bottom.getByRole('button',{name:'Voice',exact:true}).click();
        const startRecording = page.getByRole('button',{name:'Start recording',exact:true});
        assert.ok(await startRecording.isEnabled());
        await startRecording.click();
        await page.waitForFunction(()=>document.querySelector('textarea[aria-label="Clipboard text"]')?.value==='VOICE-TEST');
        await page.getByRole('button',{name:'Stop',exact:true}).click();
        await page.getByRole('button',{name:'Close',exact:true}).click();
        await page.evaluate(() => {
            Object.defineProperty(window,'SpeechRecognition',{value:undefined,configurable:true});
            Object.defineProperty(window,'webkitSpeechRecognition',{value:undefined,configurable:true});
        });
        await bottom.getByRole('button',{name:'Voice',exact:true}).click();
        assert.ok(await startRecording.isEnabled());
        await startRecording.click();
        assert.match(await page.getByRole('dialog',{name:'Voice input'}).getByRole('status').textContent(),/unavailable on this HTTP origin/);
        await page.getByRole('button',{name:'Close',exact:true}).click();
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

for (const [engine,name,touch] of [
    [chromium,'Chromium desktop',false], [firefox,'Firefox desktop',false],
    [webkit,'WebKit desktop',false], [chromium,'Chromium touch viewport',true],
    [webkit,'WebKit touch viewport',true]
]) await run(engine,name,touch);
