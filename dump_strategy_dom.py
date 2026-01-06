#!/usr/bin/env python3
"""Dump Strategy tab DOM elements related to options chain for debugging."""
import sys, json, time
from pathlib import Path
try:
    from playwright.sync_api import sync_playwright
except Exception as e:
    print(json.dumps({"error":"playwright_import", "detail": str(e)}))
    sys.exit(2)

BASE = "http://localhost:8053"
OUT_DIR = Path('/home/aarav/alpaca-options-lab/test_screenshots')
OUT_DIR.mkdir(exist_ok=True)
HTML_OUT = OUT_DIR / 'strategy_dom.html'
JSON_OUT = OUT_DIR / 'strategy_dom.json'

keywords = ['chain','options','strike','expiry','expiration','call','put','greek','delta','gamma','iv','option']

result = {'started_at': time.time(), 'matches': [], 'error': None}

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width":1400, "height":900})
    try:
        page.goto(BASE, wait_until='networkidle', timeout=30000)
        page.wait_for_timeout(800)
        # navigate to strategy tab
        tabs = ["text=Strategy","button:has-text('Strategy')","a:has-text('Strategy')","[data-tab='strategy']","[data-tab='strategy_lab']"]
        for t in tabs:
            try:
                el = page.locator(t).first
                if el and el.is_visible():
                    try:
                        el.click()
                    except:
                        pass
                    page.wait_for_timeout(800)
                    break
            except:
                continue

        # capture full body html
        html = page.content()
        with open(HTML_OUT, 'w') as f:
            f.write(html)

        # run a DOM query for elements containing keywords
        js = """() => {
            const keywords = %s;
            const matches = [];
            const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_ELEMENT, null, false);
            while(walker.nextNode()){
                const el = walker.currentNode;
                const txt = (el.innerText||"").toLowerCase();
                const attrs = Array.from(el.attributes||[]).map(a => a.name+"="+a.value).join(' ');
                for(const kw of keywords){
                    if (txt.includes(kw) || attrs.includes(kw)){
                        matches.push({
                            tag: el.tagName,
                            classes: el.className || null,
                            id: el.id || null,
                            text: (el.innerText||"").slice(0,200),
                            attrs: attrs,
                            outer: el.outerHTML.slice(0,800)
                        });
                        break;
                    }
                }
            }
            return matches;
        }""" % (json.dumps(keywords))

        matches = page.evaluate(js)
        result['matches'] = matches
        # also take a focused screenshot
        page.screenshot(path=str(OUT_DIR / 'strategy_dom_screenshot.png'), full_page=True)

    except Exception as e:
        result['error'] = str(e)
    finally:
        browser.close()

result['completed_at'] = time.time()
with open(JSON_OUT, 'w') as f:
    json.dump(result, f, indent=2)
print(json.dumps(result, indent=2))
