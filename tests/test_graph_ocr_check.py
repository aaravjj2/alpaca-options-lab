"""
Test graph rendering via screenshot and OCR (with fallback)
- Click Load Chain
- Wait for charts to appear
- Locate the primary chart element and screenshot it
- Try OCR with pytesseract; if missing, use image variance check
- Exit non-zero on failure
"""
from pathlib import Path
import sys
import time

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("Playwright not installed")
    sys.exit(1)

from PIL import Image, ImageStat

try:
    import pytesseract
    OCR_AVAILABLE = True
except Exception:
    OCR_AVAILABLE = False


def crop_element_and_save(page, locator, out_path):
    box = page.locator(locator).bounding_box()
    if not box:
        return False
    screenshot = page.screenshot()  # bytes
    img = Image.open(BytesIO(screenshot))
    left = int(box['x'])
    top = int(box['y'])
    right = left + int(box['width'])
    bottom = top + int(box['height'])
    crop = img.crop((left, top, right, bottom))
    crop.save(out_path)
    return out_path


from io import BytesIO

def analyze_image_text(img_path):
    img = Image.open(img_path)
    stat = ImageStat.Stat(img)
    variance = sum(stat.var)/len(stat.var)
    # if image is very uniform (white), variance ~0
    text = None
    if OCR_AVAILABLE:
        try:
            text = pytesseract.image_to_string(img)
        except Exception as e:
            text = None
    else:
        # Fallback: use system tesseract binary if available
        import shutil, subprocess
        if shutil.which('tesseract'):
            try:
                proc = subprocess.run(['tesseract', img_path, 'stdout', '-l', 'eng'], capture_output=True, text=True, timeout=10)
                if proc.returncode == 0:
                    text = proc.stdout
            except Exception:
                text = None
    return {
        'variance': variance,
        'text': text
    }


def test_graph_ocr():
    print('\n=== GRAPH OCR CHECK TEST ===')
    screenshots_dir = PROJECT_ROOT / 'test_screenshots'
    screenshots_dir.mkdir(exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.set_viewport_size({"width": 1400, "height": 900})
        page.goto('http://localhost:8053', wait_until='networkidle', timeout=15000)
        time.sleep(1)

        # Open Strategy tab
        try:
            tab = page.locator("text=Strategy").first
            if tab.count() > 0:
                tab.click()
                time.sleep(0.8)
        except Exception:
            pass

        # Fill ticker
        try:
            ticker = page.locator('#alpaca-ticker-input').first
            if ticker.count() > 0:
                ticker.fill('SPY')
        except Exception:
            pass

        # Click load
        load_btn = page.locator('#alpaca-load-button').first
        if load_btn.count() == 0:
            # try alternative selectors
            load_btn = page.locator("button:has-text('Load Chain')").first
        if load_btn.count() == 0:
            print('❌ Load button not found')
            browser.close()
            sys.exit(2)

        load_btn.click()
        print('Clicked load; waiting up to 20s for charts')
        page.wait_for_timeout(20000)

        # Prefer a series of likely chart selectors
        chart_selectors = [
            '#greeks-chart',
            '#greeks-chart-container',
            '#iv-surface-chart',
            '#alpaca-iv-chart',
            '.js-plotly-plot',
            "[id*='iv']",
            "[id*='greeks']",
            "[class*='chart']",
            "#alpaca-volatility-surface"
        ]

        found = None
        for sel in chart_selectors:
            try:
                loc = page.locator(sel).first
                if loc.count() > 0 and loc.is_visible():
                    bbox = loc.bounding_box()
                    if bbox and bbox['width'] > 50 and bbox['height'] > 40:
                        found = sel
                        break
            except Exception:
                continue

        if not found:
            print('⚠️ No chart element found by selectors; listing top visible divs for diagnosis')
            divs = page.locator('div').all()
            visible_divs = []
            for i, d in enumerate(divs[:200]):
                try:
                    if d.is_visible():
                        aid = d.get_attribute('id') or d.get_attribute('class') or f'div-{i}'
                        visible_divs.append(aid)
                except Exception:
                    pass
            print('Top visible divs:', visible_divs[:20])
            # Take full screenshot for manual inspection
            full_path = screenshots_dir / 'graph_full_fail.png'
            page.screenshot(path=str(full_path), full_page=True)
            print('Saved full screenshot to', full_path)
            browser.close()
            sys.exit(3)

        print('Found chart selector:', found)
        out_path = screenshots_dir / 'graph_crop.png'
        # Use locator.screenshot() for reliable element capture
        try:
            elem = page.locator(found).first
            elem.screenshot(path=str(out_path))
        except Exception:
            # Fallback to full-page crop
            box = page.locator(found).first.bounding_box()
            screenshot = page.screenshot()
            img = Image.open(BytesIO(screenshot))
            left = int(box['x'])
            top = int(box['y'])
            right = left + int(box['width'])
            bottom = top + int(box['height'])
            crop = img.crop((left, top, right, bottom))
            crop.save(str(out_path))
        browser.close()

        print('Saved cropped chart to', out_path)
        res = analyze_image_text(str(out_path))
        print('Image variance:', res['variance'])
        if res['text']:
            print('OCR text snippet:', repr(res['text'][:200]))

        # Decide pass/fail
        # If OCR finds words like 'IV' or 'Strike' or 'Vol', accept
        passed = False
        if res['text']:
            txt = res['text'].lower()
            keywords = ['iv', 'vol', 'strike', 'implied', 'volatility', 'greek', 'delta', 'theta', 'vega']
            if any(k in txt for k in keywords):
                passed = True

        # If OCR not available, use variance threshold
        if not OCR_AVAILABLE:
            print('OCR not available; using variance check')
            # Empirical threshold
            if res['variance'] > 50:
                passed = True

        if passed:
            print('✅ Graph appears rendered (pass)')
            sys.exit(0)
        else:
            print('❌ Graph not detected reliably')
            sys.exit(4)


if __name__ == '__main__':
    test_graph_ocr()
