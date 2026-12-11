import assert from 'node:assert/strict';
import {chromium, firefox, webkit} from 'playwright';

const url = process.env.TEST_TTYD_URL || 'http://127.0.0.1:17681/';
const terminalText = () => {
    const buffer = window.term.buffer.active;
    return Array.from({length:buffer.length}, (_, i) => buffer.getLine(i)?.translateToString(true) || '').join('\n');
};

async function run(engine, name, touch = false) {
    const browser = await engine.launch({headless:true});
    try {
        const context = await browser.newContext(touch ? {
            viewport:{width:390,height:844}, hasTouch:true,
            userAgent:'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Mobile Safari/537.36'
        } : {viewport:{width:1280,height:800}});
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
