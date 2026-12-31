"""Exercise the delivered offline 3D model through its visible controls."""
import base64
import csv
import json
import math
from pathlib import Path
import zlib

from playwright.sync_api import sync_playwright

docs = Path(__file__).resolve().parents[2] / 'docs'
viewer = docs / 'assembly/Turing-01.html'
with (docs / 'Parts.csv').open(encoding='utf-8-sig', newline='') as f:
    purchases = list(csv.DictReader(f))


def check(page):
    errors = []
    page.on('pageerror', lambda error: errors.append(error))
    page.set_default_timeout(90_000)
    page.goto(viewer.as_uri()+'#face')
    page.locator('#status').wait_for(state='hidden')
    model = zlib.decompress(base64.b64decode(page.locator('#model').text_content()))
    assert model == viewer.with_suffix('.glb').read_bytes()
    assert json.loads(page.locator('#catalog').text_content()) == purchases

    def button(name):
        return page.get_by_role('button', name=name, exact=True)

    def readout(selector, value):
        page.wait_for_function('([s,v]) => document.querySelector(s).textContent===v',
                               arg=[selector, value])

    def position(x, zoomed=False):
        # Project an actual cap or dial centre using the front camera.
        rect = page.locator('#viewport').bounding_box()
        cx, cz, width, height = (108,47,161,112) if zoomed else (245,150,531,365)
        focal = rect['height'] / (2*math.tan(math.radians(12)))
        d = focal * max(width/rect['width'], height/rect['height'])
        scale = focal / (d + (5 if zoomed else 0) - (16 if x == 371 else 6))
        return (rect['x'] + .5*rect['width'] + (x-cx)*scale,
                rect['y'] + .5*rect['height'] + (cz-37)*scale)

    def press(x):
        page.mouse.click(*position(x))

    readout('#runState', 'Ready')
    press(119)
    readout('#counts','1 / 210 moves')
    press(119)
    readout('#binary','00000001')
    press(75)
    readout('#runState','Running')
    page.wait_for_function('Number(document.querySelector("#timeline").value)>1.2')
    press(97)
    readout('#runState','Paused')
    press(141)
    readout('#runState','Ready')
    readout('#binary','00000000')
    press(371)
    speed = page.locator('#speed')
    assert speed.input_value() == '2'
    x,y = position(371)
    page.mouse.move(x,y)
    page.mouse.down()
    page.mouse.move(x-56,y,steps=3)
    page.mouse.up()
    assert speed.input_value() == '.5'
    page.mouse.move(x,y)
    page.mouse.wheel(0,-90)
    page.wait_for_function('document.querySelector("#speed").value==="1"')
    timeline = page.locator('#timeline')
    timeline.fill('9.518')
    readout('#counts','44 / 210 moves')
    press(119)
    readout('#counts','45 / 210 moves')
    readout('#phase small','Row 43   <')
    readout('#ops','Search · 32 executed')
    timeline.fill('45.8')
    button('Run').click()
    readout('#runState','Halted')
    readout('#ops','End · 86 executed')
    readout('#counts','210 / 210 moves')
    assert button('Step').is_disabled()
    button('Reset').click()
    readout('#runState','Ready')

    page.goto(viewer.as_uri()+'#parts')
    search = page.get_by_role('searchbox')
    search.fill('PCF8574')
    page.locator('#purchases .locate').click()
    readout('#caption b','Adafruit 5545')
    search.fill('petrockblock')
    page.locator('#purchases .locate').click()
    assert button('Controller').get_attribute('aria-pressed') == 'true'
    for query, camera in [('Adafruit 352','Adapter'),('471017268143','Rear panel'),
                          ('Konnected','Wiring'),('walnut plywood','Exterior'),
                          ('edge banding','Exterior'),('polyurethane','Exterior'),
                          ('vinyl decal','Full face')]:
        search.fill(query)
        page.locator('#purchases .locate').click()
        assert button(camera).get_attribute('aria-pressed') == 'true'
    search.fill('08 Finish')
    finish = [row for row in purchases if row['Budget']=='Finish']
    assert page.locator('#purchases .locate').count()==len(finish)
    assert page.locator('#purchases summary b').inner_text()==f"${sum(float(r['USD extended']) for r in finish):.2f}"
    button('Parts').click()
    page.set_viewport_size({'width':390,'height':760})
    button('Face').click()
    button('Buttons').click()
    page.touchscreen.tap(*position(119,zoomed=True))
    readout('#counts','1 / 210 moves')
    assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
    button('Reversal loop').click()
    assert timeline.get_attribute('max') == '18'
    assert not errors, errors
    print(f'Offline viewer passed. {len(purchases)} purchases matched, program, panel keys, dial and touch controls checked.')


if __name__ == '__main__':
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
        page = browser.new_page(viewport={'width':1100,'height':780}, has_touch=True,
                                offline=True, device_scale_factor=.65, reduced_motion='reduce')
        check(page)
        browser.close()
