"""Test the V10 welcome animation, real asset loading, reset and accessibility."""
import os
from pathlib import Path
from datetime import datetime, timezone
from playwright.sync_api import sync_playwright, expect

BASE=os.getenv('BASE_URL','http://127.0.0.1:8000')
SCREEN=Path(os.getenv('SCREENSHOT_DIR','docs/screenshots'))
SCREEN.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--single-process'])
    page=browser.new_page(viewport={'width':1440,'height':900},timezone_id='Asia/Karachi')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.clock.set_fixed_time(datetime(2026,12,30,3,0,tzinfo=timezone.utc))
    page.goto(BASE)
    stage=page.locator('.welcome-stage')
    expect(stage).to_be_visible()
    expect(stage.locator('h1')).to_contain_text('Good morning!')
    assert stage.locator('.example-list button').count()==3
    # Verify animation order; each phase has a later start delay.
    assert stage.locator('.brand-lens').evaluate("el => getComputedStyle(el).animationName")=='lens-arrive'
    assert stage.locator('.brand-complete').evaluate("el => getComputedStyle(el).animationDelay")=='0.29s'
    assert stage.locator('.welcome-brand-name').evaluate("el => getComputedStyle(el).animationDelay")=='0.57s'
    assert stage.locator('.welcome-copy').evaluate("el => getComputedStyle(el).animationDelay")=='0.83s'
    # Pause the exact CSS animations at key phases for diagnostic captures.
    page.evaluate("document.querySelectorAll('.welcome-stage *').forEach(el=>el.getAnimations().forEach(a=>{a.pause();a.currentTime=220}))")
    expect(stage.locator('.brand-complete')).to_have_css('opacity','0')
    assert float(stage.locator('.brand-lens').evaluate("el=>getComputedStyle(el).opacity"))>0.7
    page.screenshot(path=str(SCREEN/'animation_lens.png'))
    page.evaluate("document.querySelectorAll('.welcome-stage *').forEach(el=>el.getAnimations().forEach(a=>{a.pause();a.currentTime=750}))")
    expect(stage.locator('.brand-complete')).to_have_css('opacity','1')
    page.screenshot(path=str(SCREEN/'animation_leaf.png'))
    page.evaluate("document.querySelectorAll('.welcome-stage *').forEach(el=>el.getAnimations().forEach(a=>{a.finish()}))")
    expect(stage.locator('.welcome-copy')).to_have_css('opacity','1')
    expect(stage.locator('.advice-path')).to_be_visible()
    page.wait_for_function("document.querySelector('video.farm-video')?.videoWidth > 0")
    assert page.locator('.brand .brand-mark-img').evaluate('el=>el.complete&&el.naturalWidth>0')
    assert page.request.get(page.locator('link[rel=icon]').evaluate('el=>el.href')).ok
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.screenshot(path=str(SCREEN/'chat_home.png'))
    # Beginning a consultation removes the welcome farm and brand motion.
    stage.locator('.example-list button').first.click()
    expect(page.locator('.message.assistant').last).to_contain_text('What is happening in your field',timeout=20000)
    assert page.locator('.welcome-field').count()==0
    assert page.locator('.message.assistant .brand-mark-img').count()>0
    # Reset repeats the animation and updates the local-time greeting.
    page.clock.set_fixed_time(datetime(2026,12,30,9,0,tzinfo=timezone.utc))
    page.get_by_role('button',name='New conversation').first.click()
    expect(stage.locator('h1')).to_contain_text('Good afternoon!')
    assert stage.locator('.brand-complete').evaluate("el=>getComputedStyle(el).animationName")=='leaf-arrive'
    assert stage.locator('.welcome-brand-name').evaluate("el=>getComputedStyle(el).animationName")=='wordmark-reveal'
    page.wait_for_timeout(2000)
    page.set_viewport_size({'width':390,'height':844})
    page.wait_for_function("document.querySelector('.sidebar').getBoundingClientRect().right <= 1")
    expect(stage.locator('.example-list')).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.screenshot(path=str(SCREEN/'mobile_welcome.png'))
    page.emulate_media(reduced_motion='reduce')
    assert stage.locator('.welcome-brand-name').evaluate("el=>getComputedStyle(el).animationName")=='none'
    assert stage.locator('.brand-complete').evaluate("el=>getComputedStyle(el).opacity")=='1'
    assert stage.locator('.welcome-copy').evaluate("el=>getComputedStyle(el).opacity")=='1'
    assert not errors,errors
    browser.close()
    print('PASS: staged magnifier/leaf/wordmark/greeting sequence; real local logo, Blender animation and favicon loaded; animation replays on new conversation; chat removes welcome artwork; responsive layout; reduced-motion support; no JS errors.')
