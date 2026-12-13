"""Offline smoke test for an extracted quick-start kit or the repository. Needs Playwright."""
import argparse
import base64
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright


def check(root, channel, output):
    fail = []
    with sync_playwright() as pw:
        app = pw.chromium.launch(channel=channel, headless=True,
                                 args=['--disable-background-networking','--disable-component-update'])
        ctx = app.new_context(offline=True, reduced_motion="reduce")
        ctx.set_default_timeout(5000)
        page = ctx.new_page()
        editor = ctx.new_page()
        for tab in (page, editor):
            tab.on('pageerror', lambda exc: fail.append(str(exc)))
            tab.on('request', lambda req: fail.append(req.url) if req.url.startswith('http') else None)
        page.goto((root/'index.html').as_uri())
        page.wait_for_function('document.querySelector("#film").readyState>=1')
        page.evaluate('document.querySelector("#film").muted=true')
        for width in (1440,1024,820,768,390,320):
            page.set_viewport_size({'width':width,'height':820})
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), width
            assert page.locator('#scenes button').count() == 5
            assert page.locator('#presets button').count() == 3
            if width in (1440,390):
                page.screenshot(path=str(output / f'{channel}-{width}.png'), full_page=True)
            page.locator('#scenes button').last.click()
            page.wait_for_function('''() => {
              const f = document.querySelector('#film');
              return !f.paused && f.currentTime>=23 && !f.seeking;
            }''')
            page.evaluate('document.querySelector("#film").pause()')
            print('Layout and playback:',width,flush=True)

        page.set_viewport_size({'width':1280,'height':860})
        for i,at in enumerate([0,5,11.5,18,23]):
            page.locator('#scenes button').nth(i).click()
            page.wait_for_function('''t => {
                const v=document.querySelector('#film');
                return !v.paused && !v.seeking && Math.abs(v.currentTime-t)<0.9;
            }''',arg=at)
            page.evaluate('document.querySelector("#film").pause()')
            assert page.locator('#scenes button').nth(i).get_attribute('aria-current')=='true'
        page.locator('#replay').click()
        page.wait_for_function('document.querySelector("#replay").textContent==="重播"')
        for i in range(6):
            page.locator('#task').select_option(index=i)
            assert '$cinejot-astra-studio' in page.locator('#request').inner_text()
            page.locator('#copy').click()
            page.wait_for_function('document.querySelector("#copied").textContent.length>0')

        editor.goto((root/'cinejot-astra-studio/assets/motion-library/index.html').as_uri())
        assert editor.locator('nav button').count() == 24
        for scene in ('type','folio','horizon'):
            page.locator(f'[data-scene="{scene}"]').click()
            page.locator('#headline').fill('雨后的南站')
            page.locator('#byline').fill('SOUTH STATION')
            page.locator('#scrub').evaluate("s=>{s.value=1.5;s.dispatchEvent(new Event('input'))}")
            for kind in ('json','png'):
                with page.expect_download() as event:
                    page.locator('#'+kind).click()
                destination = output / (scene+'.'+kind)
                event.value.save_as(destination)
            payload = json.loads((output/(scene+'.json')).read_text(encoding='utf8'))
            assert payload['id']==scene and payload['options']['text']=='雨后的南站'
            editor.locator('#file').set_input_files(str(output/(scene+'.json')))
            editor.wait_for_function('document.querySelector("#state").textContent.includes("已导入")')
            assert editor.locator('#title').input_value() == '雨后的南站'
            assert editor.locator('#subtitle').input_value() == 'SOUTH STATION'
            assert editor.locator('#accent').input_value() == payload['options']['accent']
            editor.locator('#seek').evaluate("s=>{s.value=500;s.dispatchEvent(new Event('input'))}")
            # Compare the actual exported PNG to the corresponding editor frame.
            # Canvas rasterization can vary slightly along anti-aliased edges.
            raw = (output/(scene+'.png')).read_bytes()
            url = 'data:image/png;base64,' + base64.b64encode(raw).decode('ascii')
            delta = editor.locator('#stage').evaluate("""async (stage,url)=>{
                // Read both saved frames through the same offscreen decoder.
                // Reading the live context can change GPU acceleration between tests.
                const w=1280,h=720;
                async function pixels(src) {
                    const img=new Image(); img.src=src; await img.decode();
                    if(img.naturalWidth!==w || img.naturalHeight!==h)
                        throw Error("Wrong output dimensions");
                    const ref=document.createElement('canvas');
                    ref.width=w; ref.height=h;
                    const c=ref.getContext('2d',{willReadFrequently:true});
                    c.drawImage(img,0,0);
                    return c.getImageData(0,0,w,h).data;
                }
                const x=await pixels(url);
                const y=await pixels(stage.toDataURL());
                let peak=0, total=0, changed=0;
                for(let i=0;i<x.length;i+=4){
                    let d=0;
                    for(let j=0;j<4;++j)d=Math.max(d,Math.abs(x[i+j]-y[i+j]));
                    peak=Math.max(peak,d); total+=d;
                    if(d)++changed;
                }
                return {peak,changed,mean:total/(w*h)};
            }""",url)
            print(scene,delta,flush=True)
            assert delta['peak']<=3 and delta['mean']<.001, (scene, delta)
        assert not fail,fail
        app.close()


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    args.add_argument('--browser',choices=('chrome','msedge','chromium'),default='chrome')
    args.add_argument('--save',type=Path,help='New directory for screenshots, parameters and stills')
    opts=args.parse_args()
    with TemporaryDirectory() as tmp:
        if opts.save: opts.save.mkdir(parents=True,exist_ok=False)
        check(opts.root.resolve(),opts.browser,opts.save or Path(tmp))
