"""V10 live backend browser integration: true Blender video and local history."""
from pathlib import Path
import os, json
from playwright.sync_api import sync_playwright, expect
BASE=os.getenv('BASE_URL','http://127.0.0.1:8000')
KEY='kisan-rahnuma.conversations.v1'
SCREEN=Path(os.getenv('SCREENSHOT_DIR','docs/screenshots'))
SCREEN.mkdir(exist_ok=True,parents=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--single-process'])
    context=browser.new_context(viewport={'width':1440,'height':900},timezone_id='Asia/Karachi')
    page=context.new_page()
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(BASE)
    expect(page.get_by_text('Assistant ready')).to_be_visible(timeout=20000)
    expect(page.locator('.history-empty')).to_be_visible()
    expect(page.locator('.welcome-stage .example-list button')).to_have_count(3)
    page.wait_for_function("document.querySelector('video.farm-video')?.readyState >= 2 && document.querySelector('video.farm-video').videoWidth > 0")
    video=page.locator('video.farm-video')
    assert video.evaluate('(el)=>el.duration')>3
    page.wait_for_function("document.querySelector('video.farm-video').currentTime > 0.25")
    page.get_by_role('button',name='Pause farm animation').click()
    assert video.evaluate('el=>el.paused')
    page.get_by_role('button',name='Play farm animation').click()
    expect(page.get_by_role('button',name='Pause farm animation')).to_be_visible()
    expect(page.locator('.advice-stage').last).to_have_css('opacity','1',timeout=10000)
    page.screenshot(path=str(SCREEN/'v10_animated_welcome.png'))
    composer=page.get_by_role('textbox',name='Write your farming question')
    def ask(text,expected):
        composer.fill(text);composer.press('Enter')
        expect(page.locator('article.message.assistant').last).to_contain_text(expected,timeout=20000)
    # Build a case and verify the exact full response persists.
    ask('Wheat','What is happening in your field')
    ask('yellow patches','Yellow patches and leaf yellowing')
    saved=page.evaluate(f'JSON.parse(localStorage.getItem("{KEY}"))')
    assert len(saved['conversations'])==1 and saved['conversations'][0]['crop']=='wheat'
    assert saved['conversations'][0]['messages'][-1]['response']['sources']
    first=saved['conversations'][0]['id']
    assert page.locator('video.farm-video').count()==0
    page.get_by_role('button',name='New conversation').first.click()
    expect(page.locator('.welcome-stage')).to_be_visible()
    expect(page.locator('.history-row')).to_have_count(1)
    ask('my rice crop has slow growth','Slow growth')
    expect(page.locator('.history-row')).to_have_count(2)
    saved=page.evaluate(f'JSON.parse(localStorage.getItem("{KEY}"))')
    second=saved['activeId']
    assert first!=second
    page.reload()
    expect(page.locator('article.message.assistant').last).to_contain_text('Slow growth')
    expect(page.locator('.history-row')).to_have_count(2)
    page.locator('.history-open').filter(has_text='yellow patches').click()
    expect(page.locator('article.message.assistant').last).to_contain_text('Yellow patches and leaf yellowing')
    expect(page.locator('.topbar').first).to_contain_text('Talking about wheat')
    # Context of reopened conversation is sent, not that of the newer rice chat.
    with page.expect_request(lambda req:req.url.endswith('/api/v1/chat') and req.method=='POST') as req:
        composer.fill('soil is normal');composer.press('Enter')
    assert req.value.post_data_json['crop_context']=='wheat'
    assert req.value.post_data_json['previous_question']
    expect(page.locator('article.message.assistant .thinking')).to_have_count(0,timeout=20000)
    page.screenshot(path=str(SCREEN/'v10_saved_history.png'))
    # Clear a single chat and verify it is removed after reload.
    page.once('dialog',lambda d:d.accept())
    page.get_by_role('button',name='Delete conversation: my rice crop has slow growth').click()
    expect(page.locator('.history-row')).to_have_count(1)
    page.reload()
    expect(page.locator('.history-row')).to_have_count(1)
    assert page.evaluate(f'JSON.parse(localStorage.getItem("{KEY}")).conversations[0].id')==first
    # Preserve an unfinished request (e.g. a new chat before response arrives).
    page.get_by_role('button',name='New conversation').first.click()
    def hold(route):route.abort()
    page.route('**/api/v1/chat',hold)
    # Insert a persisted interrupted query equivalent to closing before response.
    page.evaluate(f'''() => {{const state=JSON.parse(localStorage.getItem("{KEY}"));const id="unfinished-test";state.activeId=id;state.conversations.unshift({{id,title:"cotton leaves curling",createdAt:Date.now(),updatedAt:Date.now(),messages:[{{id:1,role:"user",text:"cotton leaves curling"}}],crop:null,previous:null}});localStorage.setItem("{KEY}",JSON.stringify(state));}}''')
    page.unroute('**/api/v1/chat',hold)
    page.reload()
    expect(page.get_by_role('button',name='Try again')).to_be_visible()
    page.get_by_role('button',name='Try again').click()
    expect(page.locator('article.message.assistant .answer')).to_be_visible(timeout=20000)
    assert page.locator('article.message.user').count()==1
    # Mobile history and clear all.
    page.set_viewport_size({'width':390,'height':844})
    page.get_by_role('button',name='Open menu').click()
    expect(page.get_by_role('region',name='Saved conversations')).to_be_visible()
    expect(page.locator('.history-row')).to_have_count(2)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.screenshot(path=str(SCREEN/'v10_mobile_history.png'))
    page.once('dialog',lambda d:d.accept())
    page.get_by_role('button',name='Clear all history').click()
    expect(page.locator('.welcome-stage')).to_be_visible()
    page.reload()
    expect(page.locator('.history-empty')).to_have_count(1)
    assert page.evaluate(f'JSON.parse(localStorage.getItem("{KEY}")).conversations.length')==0
    page.emulate_media(reduced_motion='reduce')
    page.reload()
    page.wait_for_function("document.querySelector('video.farm-video')?.paused")
    page.wait_for_function("document.querySelector('.sidebar').getBoundingClientRect().right <= 1")
    page.screenshot(path=str(SCREEN/'v10_mobile_welcome.png'))
    assert not errors,errors
    browser.close()
    # Storage disabled: active conversation works, and loss-of-persistence is visible.
    browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--single-process'])
    context=browser.new_context()
    context.add_init_script("Storage.prototype.setItem=function(){throw new DOMException('quota','QuotaExceededError')}")
    page=context.new_page();page.goto(BASE)
    composer=page.get_by_role('textbox',name='Write your farming question')
    composer.fill('Wheat');composer.press('Enter')
    expect(page.locator('article.message.assistant').last).to_contain_text('What is happening in your field',timeout=20000)
    expect(page.locator('.history-warning')).to_contain_text('could not be saved')
    context.close()
    browser.close()
    print('PASS: actual 3D animation playback, pause/play and reduced motion; separate cases stored in localStorage; refresh restores active transcript including source links; reopen retains correct crop and context; individual deletion, clear all, interrupted question retry, mobile panel, and storage failure warning; no JavaScript errors.')
