from __future__ import annotations

import os
import re
import time
from typing import Dict, Any, Optional
from urllib.request import urlopen
from urllib.error import URLError

from playwright.sync_api import Page, expect, TimeoutError as PWTimeout

THINK_MS = 250


# ------------------------------- tiny utils ---------------------------------

def _pause(ms=THINK_MS): time.sleep(ms/1000.0)

def sval(x) -> str:
    if x is None:
        return ""
    s = str(x)
    if s.endswith(".0") and s[:-2].isdigit():
        s = s[:-2]
    return s.strip()


def nap(ms: int = 250):
    time.sleep(ms / 1000)


def wait_idle(page: Page, extra_ms: int = 0):
    page.wait_for_load_state("domcontentloaded")
    try:
        # Adamjee portal logs out after ~2 mins of inactivity. The default 60s timeout
        # for networkidle can contribute to this if it happens twice.
        # We reduce the timeout to 30s to be safer.
        page.wait_for_load_state("networkidle", timeout=30000)
    except PWTimeout:
        print("[WARN] 'networkidle' timed out after 30s. Continuing, but page may not be fully stable.")
    if extra_ms:
        nap(extra_ms)


def click_anywhere_to_close_overlay(page: Page):
    page.locator("body").click(position={"x": 5, "y": 5})
    nap(150)


def click_safely(locator, label="element", timeout=9000):
    expect(locator).to_be_visible(timeout=timeout)
    locator.scroll_into_view_if_needed()
    locator.click()


# --------------------------- generic form helpers ---------------------------

def fill_and_blur_robust(page: Page, css: str, value: str, label: str, retries: int = 4, wait_ms: int = 600):
    """
    A robust filler for fields like 'Insured Name' that sometimes get cleared
    after blur or after async postback. 
    This will:
      - fill the value
      - blur
      - verify if value survived
      - if the value disappears => refill again with retries
    """
    if not value:
        print(f"[SKIP] {label} -> empty input")
        return ""

    for attempt in range(1, retries + 1):
        try:
            el = page.locator(css).first
            expect(el).to_be_visible(timeout=10000)

            # click + clear any existing value
            try: el.click()
            except Exception: pass
            try:
                if el.input_value():
                    el.press("Control+a")
                    el.press("Delete")
            except Exception:
                pass

            el.fill(value)
            nap(150)

            # blur
            try:
                el.press("Tab")
            except Exception:
                click_anywhere_to_close_overlay(page)

            nap(wait_ms)  # let async postbacks run

            # verify
            try:
                after = (el.input_value() or "").strip()
            except Exception:
                after = ""

            if after.lower() == value.lower():
                print(f"[OK]  {label} -> '{after}' (attempt {attempt}/{retries})")
                return after
            else:
                print(f"[WARN] {label} lost after blur (attempt {attempt}/{retries}) -> retrying...")
                nap(300)

        except Exception as e:
            print(f"[ERROR] fill_and_blur_robust failed attempt {attempt} for {label}: {e}")
            nap(300)

    print(f"[FAIL] {label} could not be stabilized, last attempt value missing")
    return value


def fill_and_blur(page: Page, css: str, value: str, label: str):
    if not value:
        print(f"[SKIP] {label} -> value is empty")
        return ""
    el = page.locator(css).first
    expect(el).to_be_visible(timeout=10000)
    try:
        el.click()
    except Exception:
        pass
    try:
        if el.input_value():
            el.press("Control+a")
            el.press("Delete")
    except Exception:
        pass
    el.fill(value)
    try:
        el.press("Tab")
    except Exception:
        click_anywhere_to_close_overlay(page)
    try:
        after = el.input_value().strip()
    except Exception:
        after = value
    print(f"[OK]  {label} -> '{after}'")
    return after

def fill_and_verify(page: Page, css: str, value: str, label: str, retries: int = 3, delay_ms: int = 200) -> bool:
    if not value:
        print(f"[SKIP] {label} -> value is empty")
        return True # Consider empty value as successfully skipped

    print(f"[DEBUG] fill_and_verify called for {label} (CSS: {css}) with value: '{value}'")
    for attempt in range(retries + 1):
        el = page.locator(css).first
        expect(el).to_be_visible(timeout=10000)
        try:
            el.click()
        except Exception:
            pass
        try:
            if el.input_value():
                el.press("Control+a")
                el.press("Delete")
        except Exception:
            pass
        el.fill(value)
        nap(delay_ms) # Give some time for potential JS to react

        current_value = el.input_value().strip()
        print(f"[DEBUG] {label} (Attempt {attempt + 1}): After filling, current value is '{current_value}'")
        if current_value == value:
            print(f"[OK]  {label} -> '{current_value}' (verified on attempt {attempt + 1})")
            try:
                el.press("Tab")
            except Exception:
                click_anywhere_to_close_overlay(page)
            return True
        else:
            print(f"[WARN] {label} -> Expected '{value}', but found '{current_value}' on attempt {attempt + 1}. Retrying...")
            nap(delay_ms * 2) # Longer delay before retry

    print(f"[FAIL] {label} -> Could not verify value after {retries + 1} attempts. Last value: '{current_value}'")
    return False


def select_native(page: Page, select_css: str, *, label: Optional[str] = None, value: Optional[str] = None) -> bool:
    try:
        el = page.locator(select_css)
        if not el.count():
            return False
        expect(el).to_be_attached(timeout=4000)
        if label:
            el.select_option(label=label)
        elif value:
            el.select_option(value=value)
        else:
            return False
        nap(120)
        return True
    except Exception:
        return False

def select_registration_place(page: Page, label: str = "Dubai"):
    print("[LOG] Selecting Place of Registration...")
    if select_native(page, "select[name='ctl00$cphContent$fddlRegEmirate']", label=label):
        print(f"[OK]  Place of Registration -> '{label}' (native)")
        return
    
    # Pre-emptive JS fallback
    try:
        page.eval_on_selector(
            "select[name='ctl00$cphContent$fddlRegEmirate']",
            """(el, text) => {
                const want = text.trim().toLowerCase();
                const opt = Array.from(el.options).find(o => (o.textContent||'').trim().toLowerCase() === want);
                if (opt) { el.value = opt.value; } else { el.value = text; }
                el.dispatchEvent(new Event('change', { bubbles: true }));
            }""",
            label,
        )
        nap(150)
        # Verify if it reflected in the bootstrap button text
        btn = page.locator("button[data-id='ctl00_cphContent_fddlRegEmirate']").first
        if btn.count() and label.lower() in btn.inner_text().lower():
             print(f"[OK]  Place of Registration -> '{label}' (pre-emptive JS)")
             return
    except Exception: pass

    ok = select_bootstrap_visible_menu(
        page,
        "button[data-id='ctl00_cphContent_fddlRegEmirate']",
        label,
        search_index=2
    )
    if ok:
        print(f"[OK]  Place of Registration -> '{label}' (bootstrap)")
        return
    
    print(f"[WARN] Failed to select Place of Registration '{label}'")

def select_color(page: Page, label: str = "BIEGE"):
    print("[LOG] Selecting Body Color...")
    if select_native(page, "select[name='ctl00$cphContent$fddlBodyColor']", label=label):
        print(f"[OK]  Body Color -> '{label}' (native)")
        return

    # Pre-emptive JS fallback
    try:
        page.eval_on_selector(
            "select[name='ctl00$cphContent$fddlBodyColor']",
            """(el, text) => {
                const want = text.trim().toLowerCase();
                const opt = Array.from(el.options).find(o => (o.textContent||'').trim().toLowerCase() === want);
                if (opt) { el.value = opt.value; } else { el.value = text; }
                el.dispatchEvent(new Event('change', { bubbles: true }));
            }""",
            label,
        )
        nap(150)
        btn = page.locator("button[data-id='ctl00_cphContent_fddlBodyColor']").first
        if btn.count() and label.lower() in btn.inner_text().lower():
             print(f"[OK]  Body Color -> '{label}' (pre-emptive JS)")
             return
    except Exception: pass

    ok = select_bootstrap_visible_menu(
        page,
        "button[data-id='ctl00_cphContent_fddlBodyColor']",
        label,
        search_index=19
    )
    if ok:
        print(f"[OK]  Body Color -> '{label}' (bootstrap)")
        return
    
    print(f"[WARN] Failed to select Body Color '{label}'")

def select_nationality(page: Page, label: str = "United Arab Emirates"):
    print("[LOG] Selecting Nationality...")
    if select_native(page, "select[name='ctl00$cphContent$fddlNationality']", label=label):
        print(f"[OK]  Nationality -> '{label}' (native)")
        return

    # Pre-emptive JS fallback
    try:
        page.eval_on_selector(
            "select[name='ctl00$cphContent$fddlNationality']",
            """(el, text) => {
                const want = text.trim().toLowerCase();
                const opt = Array.from(el.options).find(o => (o.textContent||'').trim().toLowerCase() === want);
                if (opt) { el.value = opt.value; } else { el.value = text; }
                el.dispatchEvent(new Event('change', { bubbles: true }));
            }""",
            label,
        )
        nap(150)
        btn = page.locator("button[data-id='ctl00_cphContent_fddlNationality']").first
        if btn.count() and label.lower() in btn.inner_text().lower():
             print(f"[OK]  Nationality -> '{label}' (pre-emptive JS)")
             return
    except Exception: pass

    ok = select_bootstrap_visible_menu(
        page,
        "button[data-id='ctl00_cphContent_fddlNationality']",
        label,
        search_index=7
    )
    if ok:
        print(f"[OK]  Nationality -> '{label}' (bootstrap)")
        return
    
    print(f"[WARN] Failed to select Nationality '{label}'")


def select_place_of_birth(page: Page, label: str = "India"):
    print("[LOG] Selecting Place of Birth...")
    if select_native(page, "select[name='ctl00$cphContent$fddlPlaceofBirth']", label=label):
        print(f"[OK]  Place of Birth -> '{label}' (native)")
        return

    # Pre-emptive JS fallback
    try:
        page.eval_on_selector(
            "select[name='ctl00$cphContent$fddlPlaceofBirth']",
            """(el, text) => {
                const want = text.trim().toLowerCase();
                const opt = Array.from(el.options).find(o => (o.textContent||'').trim().toLowerCase() === want);
                if (opt) { el.value = opt.value; } else { el.value = text; }
                el.dispatchEvent(new Event('change', { bubbles: true }));
            }""",
            label,
        )
        nap(150)
        btn = page.locator("button[data-id='ctl00_cphContent_fddlPlaceofBirth']").first
        if btn.count() and label.lower() in btn.inner_text().lower():
             print(f"[OK]  Place of Birth -> '{label}' (pre-emptive JS)")
             return
    except Exception: pass

    ok = select_bootstrap_visible_menu(
        page,
        "button[data-id='ctl00_cphContent_fddlPlaceofBirth']",
        label,
        search_index=10
    )
    if ok:
        print(f"[OK]  Place of Birth -> '{label}' (bootstrap)")
        return
    
    print(f"[WARN] Failed to select Place of Birth '{label}'")


def select_bootstrap_visible_menu(page: Page, open_btn_css: str, text_label: str, search_index: int = 0) -> bool:
    btn = page.locator(open_btn_css).first
    if not btn.count():
        return False

    # Reduced retries from 6 to 3 to speed up failures
    for _ in range(3):
        btn.scroll_into_view_if_needed()
        btn.click()
        nap(200) # Reduced from 250
        menu = page.locator("div.dropdown-menu.open").first
        if menu.count() and menu.is_visible():
            # use any visible search input (index differences across pages)
            sb_inputs = menu.locator("div.bs-searchbox input")
            box = sb_inputs.nth(search_index if sb_inputs.count() > search_index else 0)
            if box.count():
                try:
                    box.click()
                    box.fill(text_label)
                    nap(200) # Reduced from 300
                except Exception:
                    pass
            # try exact option; else active; else first
            opt = menu.locator("ul[role='listbox'] li a span.text",
                               has_text=re.compile(rf"^{re.escape(text_label)}\s*$", re.I)).first
            if not opt.count():
                opt = menu.locator("ul[role='listbox'] li.active a span.text").first
            if not opt.count():
                opt = menu.locator("ul[role='listbox'] li a span.text").first
            if opt.count():
                opt.click()
                # verify menu is closed after selection
                expect(menu).to_be_hidden(timeout=4000)
                nap(100) # Reduced from 120
                return True
        # close any hidden-open dropdown before retry
        click_anywhere_to_close_overlay(page)
        nap(150) # Reduced from 200
    return False


def select_native_or_bootstrap(page: Page, *, select_css: str, button_selector: str, label: str,
                               search_index: int = 0) -> bool:
    if select_native(page, select_css, label=label):
        print(f"[OK]  Select '{label}' via native {select_css}")
        return True
    return select_bootstrap_visible_menu(page, button_selector, label, search_index)


# ---------------------------- adamjee-specific bits -------------------------

def handle_success_modal_if_any(page: Page):
    modal = page.locator("div.sweet-alert, .swal2-popup, .modal.in, .modal.show").first
    if not modal.count() or not modal.is_visible():
        return
    text = ""
    for sel in ("h2", ".swal2-title", ".sa-message", ".swal2-html-container", "p", ".modal-body"):
        node = modal.locator(sel).first
        if node.count():
            try:
                text = node.inner_text().strip()
                break
            except Exception:
                pass
    for ok_sel in ("button:has-text('Ok')", "button:has-text('OK')", ".confirm", ".swal2-confirm"):
        ok = modal.locator(ok_sel).first
        if ok.count():
            try:
                ok.click()
                print(f"[OK]  Success modal closed -> {text or 'Success'}")
                break
            except Exception:
                pass


def check_error_modal(page: Page):
    modal = page.locator("div.sweet-alert, .swal2-popup, .modal.in, .modal.show").filter(
        has_text=re.compile(r"\berror\b", re.I)
    ).first
    if modal.count() and modal.is_visible():
        msg = ""
        for sel in ("p", ".sa-message", ".swal2-html-container", ".modal-body"):
            node = modal.locator(sel).first
            if node.count():
                try:
                    msg = node.inner_text().strip()
                    break
                except Exception:
                    pass
        for ok_sel in ("button:has-text('Ok')", "button:has-text('OK')", ".confirm", ".swal2-confirm"):
            ok = modal.locator(ok_sel).first
            if ok.count():
                try:
                    ok.click()
                except Exception:
                    pass
        raise RuntimeError(f"Portal error modal: {msg or 'Unknown error'}")


def open_menu_item(page: Page, top_label: str, sub_label: str):
    for attempt in range(2):
        try:
            page.evaluate("window.scrollTo(0,0)")
            nap(150)
            top = page.get_by_role("link", name=re.compile(top_label, re.I)).first
            if not top.count():
                top = page.locator("div.blue ul.mega-menu > li:has(> a.dc-mega)").filter(
                    has_text=re.compile(top_label, re.I)
                ).first
            click_safely(top, f"menu '{top_label}'", timeout=6000)
            top.hover()
            nap(200)
            sub = page.locator("a.mega-unit.mega-hdr", has_text=re.compile(sub_label, re.I)).first
            click_safely(sub, f"submenu '{sub_label}'", timeout=6000)
            return
        except Exception as e:
            print(f"[ERROR] Error in open_menu_item for {top_label} -> {sub_label}: {e}")
            if attempt == 0:
                page.reload()
                wait_idle(page, 300)
                continue
            raise


def set_claim_free_years(page: Page, label: str = "0-0 Year") -> bool:
    """
    Sets Claim Free Years reliably even when the Bootstrap menu renders 'open but hidden'.
    Accepts '0-0', '0-0 year', '0 - 0', etc. (case/space-insensitive).
    """
    print(f"[DEBUG] set_claim_free_years called with label: {label}")
    want = label.strip().lower().replace(" ", "")
    candidates = {want, want.replace("Year", ""), "0-0", "0-0Year", "00", "0 - 0", "0 – 0"}

    # 0) Native select is the most reliable if present
    try:
        if select_native(page, "select[name='ctl00$cphContent$fddlClaimYears']", label=label):
            print(f"[DEBUG] Claim Free Years '{label}' set via native select")
            return True
    except Exception as e:
        print(f"[WARN] Native select for Claim Free Years failed: {e}")

    btn = page.locator("button[data-id='ctl00_cphContent_fddlClaimYears']").first
    if not btn.count():
        print("[WARN] Claim Free Years button not found")
        return False

    # 1) PRE-EMPTIVE JS fallback (Strategy 1 - FASTEST)
    try:
        print("[DEBUG] Trying pre-emptive JS fallback for Claim Free Years")
        page.eval_on_selector(
            "select[name='ctl00$cphContent$fddlClaimYears']",
            """(el, text) => {
                const want = (text || '').trim().toLowerCase();
                const norm = s => (s||'').toLowerCase().replace(/\s+/g,'');
                const options = Array.from(el.options);
                const byExact = options.find(o => norm(o.textContent).includes(norm(text)) || norm(o.text).includes(norm(text)));
                const fallback = options.find(o => norm(o.textContent).includes('0-0') || norm(o.text).includes('0-0'));
                const chosen = byExact || fallback || options[0];
                if (chosen) {
                  el.value = chosen.value;
                  el.dispatchEvent(new Event('change', {bubbles:true}));
                }
            }""",
            label
        )
        nap(200) # Reduced from 500
        btn_text = btn.locator(".filter-option").inner_text().strip().lower().replace(" ", "")
        if any(c in btn_text for c in candidates):
            print(f"[OK]  Claim Free Years '{label}' via pre-emptive JS fallback")
            return True
    except Exception as e:
        print(f"[WARN] Pre-emptive JS fallback for Claim Free Years failed: {e}")

    def menu_visible():
        m = page.locator("div.dropdown-menu.open").first
        return m if (m.count() and m.is_visible()) else None

    # 2) Visible Bootstrap menu selection with retries
    # Reduced retries from 5 to 3
    for attempt in range(3):
        print(f"[DEBUG] set_claim_free_years: Bootstrap attempt {attempt + 1}")
        try:
            btn.scroll_into_view_if_needed()
            btn.click(force=True)
            nap(250) # Reduced from 500
            menu = menu_visible()
            if not menu:
                print("[DEBUG] Bootstrap menu not visible, clicking away to retry.")
                click_anywhere_to_close_overlay(page)
                continue

            # if there's a search box, type the label
            sb = menu.locator("div.bs-searchbox input").first
            if sb.count():
                print(f"[DEBUG] Search box found, filling with '{label}'")
                sb.click(force=True)
                sb.fill(label)
                nap(200) # Reduced from 500

            # exact option by text (robust match)
            def visible_opt(selector_text: str):
                return menu.locator(
                    "ul[role='listbox'] li a span.text",
                    has_text=re.compile(rf"^\s*{re.escape(selector_text)}\s*$", re.I)
                ).first

            # try several textual variants
            tried = False
            for cand in list(candidates):
                opt = visible_opt(cand.replace("year", "").strip())
                if opt.count():
                    print(f"[DEBUG] Found option with candidate: '{cand}'")
                    opt.click(force=True)
                    tried = True
                    break
            if not tried:
                # active or first item as fallback
                opt = menu.locator("ul[role='listbox'] li.active a span.text").first
                if not opt.count():
                    opt = menu.locator("ul[role='listbox'] li a span.text").first
                if opt.count():
                    print("[DEBUG] No exact match, clicking first/active option.")
                    opt.click(force=True)

            # verify the menu closed and button text reflects the choice
            try:
                expect(menu).to_be_hidden(timeout=5000)
            except Exception:
                click_anywhere_to_close_overlay(page)

            try:
                btn_text = btn.locator(".filter-option").inner_text().strip().lower().replace(" ", "")
            except Exception:
                btn_text = ""
            if any(c in btn_text for c in candidates):
                print(f"[OK]  Claim Free Years '{label}' via bootstrap menu")
                return True
        except Exception as e:
            print(f"[WARN] Bootstrap attempt {attempt + 1} failed: {e}")

    # 3) Keyboard fallback: open → type → Enter → verify change
    try:
        print("[DEBUG] Trying keyboard fallback for Claim Free Years")
        btn.click(force=True); nap(200)
        menu = menu_visible()
        if menu:
            sb = menu.locator("div.bs-searchbox input").first
            if sb.count():
                sb.click(force=True); sb.fill(label); nap(200)
            page.keyboard.press("Enter")
            try:
                expect(menu).to_be_hidden(timeout=3000)
            except Exception:
                click_anywhere_to_close_overlay(page)
            btn_text = btn.locator(".filter-option").inner_text().strip().lower().replace(" ", "")
            if any(c in btn_text for c in candidates):
                print(f"[OK]  Claim Free Years '{label}' via keyboard fallback")
                return True
    except Exception as e:
        print(f"[WARN] Keyboard fallback for Claim Free Years failed: {e}")

    print("[WARN]  Claim Free Years could not be set (all strategies failed)")
    return False


def set_yes_no_toggle(page: Page, parent_id: str, desired_state: str, label: str):
    """
    Handles the custom toggle switches for Yes/No options.
    parent_id: The unique part of the update panel ID (e.g., 'UpPEP').
    desired_state: 'Yes' or 'No'.
    """
    try:
        state = desired_state.strip().lower()
        if state not in ["yes", "no"]:
            print(f"[WARN] Invalid state '{desired_state}' for toggle '{label}'. Skipping.")
            return

        toggle_on = page.locator(f"div[id='ctl00_cphContent_{parent_id}'] label.toggle-on")
        toggle_off = page.locator(f"div[id='ctl00_cphContent_{parent_id}'] label.toggle-off")

        if toggle_on.is_disabled() or toggle_off.is_disabled():
            print(f"[OK]  Toggle '{label}' is disabled. Skipping.")
            return

        if state == "yes" and "off" in toggle_off.get_attribute("class"):
            toggle_on.click()
            print(f"[OK]  Set toggle '{label}' to YES")
        elif state == "no" and "on" in toggle_on.get_attribute("class"):
            toggle_off.click()
            print(f"[OK]  Set toggle '{label}' to NO")
        else:
            print(f"[OK]  Toggle '{label}' is already set to '{desired_state.upper()}'")
        nap(150)
    except Exception as e:
        print(f"[WARN] Could not set toggle '{label}': {e}")


def download_quote_pdf_from_popup(page: Page, artifacts_dir: str, record_id: str) -> Optional[str]:
    file_name = f"{record_id}_adamjee_quote.pdf"
    pdf_path = os.path.join(artifacts_dir, file_name)
    try:
        with page.context.expect_page() as ev:
            page.locator("input[name='ctl00$cphContent$fbtnPrint']").click()
        popup = ev.value
        popup.wait_for_load_state()
        
        print_quote_btn = popup.locator("input[value='Print Quote']")
        if print_quote_btn.count():
             with popup.context.expect_download() as download_info:
                print_quote_btn.click()
             download = download_info.value
             download.save_as(pdf_path)
             print(f"✅ PDF downloaded via download event at: {pdf_path}")
             return pdf_path

        pdf_url = popup.url
        print("PDF URL =>", pdf_url)
        with urlopen(pdf_url) as resp, open(pdf_path, "wb") as out:
            out.write(resp.read())
        print(f"✅ PDF downloaded via URL at: {pdf_path}")
        return pdf_path
    except Exception as e:
        print(f"⚠️ Could not download PDF: {e}")
        page.screenshot(path=os.path.join(artifacts_dir, "quote_popup_FAIL.png"), full_page=True)
        return None


# ------------------------------- main flow ----------------------------------

def verify_and_refill_critical_fields(page: Page, row: Dict[str, Any], max_retries: int = 1):
    """
    Verifies that critical fields have the correct values right before submission,
    and refills them if they are empty or incorrect. This is to combat issues
    where filling one field clears another.
    """
    print("[LOG] Starting final verification of critical fields...")
    critical_fields = {
        "Insured Name": {
            "css": "input[name='ctl00$cphContent$ftxtInsuredName']",
            "value": sval(row.get("insured_name")),
            "type": "input"
        },

        # "Mobile Number": {
        #     "css": "input[name='ctl00$cphContent$ftxtInsrMobile']",
        #     "value": sval(row.get("mobile")),
        #     "type": "input"
        # },
        # "Email ID": {
        #     "css": "input[name='ctl00$cphContent$ftxtInsrEmail']",
        #     "value": sval(row.get("email")),
        #     "type": "input"
        # },
        # "Emirates ID": {
        #     "css": "input[name='ctl00$cphContent$ftxtEmiratesID']",
        #     "value": sval(row.get("emirates_id")),
        #     "type": "input"
        # },

        "License Number": {
            "css": "input[name='ctl00$cphContent$ftxtLicenseNo']",
            "value": sval(row.get("license_no")),
            "type": "input"
        },

        
        # "License Issue Date": {
        #     "css": "input[name='ctl00$cphContent$fdplLicenseIssueDate$fdplLicenseIssueDate_rtxtDate']",
        #     "value": sval(row.get("license_issue_date")),
        #     "type": "input"
        # },

        "Claim Free Years": {
            "css": "button[data-id='ctl00_cphContent_fddlClaimYears']",
            "value": sval(row.get("claim_free_years", "0-0")),
            "type": "dropdown"
        },

        "Nationality": {
            "css": "select[name='ctl00$cphContent$fddlNationality']",
            "value": sval(row.get("nationality")),
            "type": "dropdown"
        },


    }

    for i in range(max_retries):
        all_ok = True
        print(f"[LOG] Verification attempt {i+1}/{max_retries}...")
        for label, field_info in critical_fields.items():
            if not field_info["value"]:
                continue # Skip empty fields

            current_value = ""
            if field_info["type"] == "input":
                try:
                    current_value = page.locator(field_info["css"]).input_value().strip()
                except Exception:
                    current_value = ""
            elif field_info["type"] == "dropdown":
                try:
                    current_value = page.locator(field_info["css"]).locator(".filter-option-inner-inner").inner_text().strip()
                except Exception:
                    current_value = ""

            # Normalize values for comparison
            expected_value_norm = field_info["value"].lower().replace(" ", "")
            current_value_norm = current_value.lower().replace(" ", "")
            
            # For claim free years, we need to be more flexible with the comparison
            if label == "Claim Free Years":
                candidates = {expected_value_norm, expected_value_norm.replace("year", ""), "0-0", "0-0year", "00", "0-0years"}
                if any(c in current_value_norm for c in candidates):
                    continue # It's a match

            if current_value_norm != expected_value_norm:
                all_ok = False
                print(f"[WARN] Field '{label}' has incorrect value. Expected: '{field_info['value']}', Found: '{current_value}'. Refilling...")
                if field_info["type"] == "input":
                    fill_and_verify(page, field_info["css"], field_info["value"], label)
                elif field_info["type"] == "dropdown":
                    if label == "Nationality":
                        select_nationality(page, field_info["value"])
                    else:
                        set_claim_free_years(page, field_info["value"])
        
        if all_ok:
            print("[OK] All critical fields verified successfully.")
            return
        
        nap(500) # Wait a bit before the next verification loop

    print("[FAIL] Could not stabilize critical fields after multiple attempts.")


def run_adamjee_flow(page: Page, row: Dict[str, Any], artifacts_dir: str) -> Dict[str, str]:
    base = sval(row.get("base_url") or "https://mportaluae.adamjeeinsurance.ae/")
    rid = sval(row.get("record_id") or "case")
    os.makedirs(artifacts_dir, exist_ok=True)

    print(f"[LOG] Go to login: {base}")
    page.set_default_timeout(60000)
    page.goto(base, wait_until="domcontentloaded")

    # ---------- 1. Login ----------
    if page.locator("input[name='ctl00$cphBody$ftxtUserName']").count():
        u, p = sval(row.get("username")), sval(row.get("password"))
        fill_and_blur(page, "input[name='ctl00$cphBody$ftxtUserName']", u, "Username")
        fill_and_blur(page, "input[name='ctl00$cphBody$ftxtPassword']", p, "Password")
        click_safely(page.locator("input[name='ctl00$cphBody$fbtnLogin']"), "Login")
        wait_idle(page, 400)
    print("[OK]  Logged in")
    page.wait_for_url("https://mportaluae.adamjeeinsurance.ae/UserArea/DashBoard.aspx")

    # ---------- 2. Navigate to Comp Policy Entry ----------
    print("[LOG] Navigating to Comp Policy Entry...")
    open_menu_item(page, "Transactions", "MOTOR")
    comp_entry = page.locator("div.divTest1 ul li div ul div li").filter(
        has_text=re.compile("Comp Policy Entry", re.I)
    ).first
    click_safely(comp_entry, "Comp Policy Entry")
    page.wait_for_url(re.compile(r"/Transactions/ECT001_01\.aspx"), timeout=30000)
    title = page.locator("span#ctl00_flblPageTitle").inner_text()
    print(f"[OK]  On Policy page -> {title}")

    # ---------- 3. Fill Policy Form (New Single Page Flow) ----------
    print("[LOG] Starting to fill the comprehensive policy form...")

    individual_radio = page.locator("input#ctl00_cphContent_rblCustomer_0")
    if individual_radio.count() and not individual_radio.is_checked():
        individual_radio.click()
        print("[OK]  Selected Customer Type: Individual")

    # --- Top Section ---
    select_registration_place(page, sval(row.get("registration_place")))
    fill_and_blur(page, "input[name='ctl00$cphContent$fntxtTcfNo']", sval(row.get("tcf_no")), "TCF Number")
    fill_and_verify(page, "input[name='ctl00$cphContent$ftxtInsuredName']", sval(row.get("insured_name")), "Insured Name")

    same_as_insured_checkbox = page.locator("input[id='ctl00_cphContent_cbDefaultInsuredName']")
    if same_as_insured_checkbox.count() and not same_as_insured_checkbox.is_checked():
        same_as_insured_checkbox.click()
        print("[OK] Checked 'Driver Name Same as Insured'")
        
    fill_and_verify(page, "input[name='ctl00$cphContent$ftxtLicenseNo']", sval(row.get("license_no")), "License Number")
    fill_and_blur(page, "input[name='ctl00$cphContent$fdplLicenseIssueDate$fdplLicenseIssueDate_rtxtDate']", sval(row.get("license_issue_date")), "License Issue Date")
    click_anywhere_to_close_overlay(page)

    # NOTE: Claim Free Years moved AFTER all postback-triggering fields (DOB, Nationality, etc.)
    # to prevent async postbacks from clearing the value.

    fill_and_blur(page, "input[name='ctl00$cphContent$fdpLicenseExpiryDate$fdpLicenseExpiryDate_rtxtDate']", sval(row.get("license_expiry_date")), "License Expiry Date")
    click_anywhere_to_close_overlay(page)    

    fill_and_blur(page, "input[name='ctl00$cphContent$fdtpDob$fdtpDob_rtxtDate']", sval(row.get("dob")), "Date of Birth")
    click_anywhere_to_close_overlay(page)

    select_nationality(page, sval(row.get("nationality")))
    fill_and_verify(page, "input[name='ctl00$cphContent$ftxtInsrMobile']", sval(row.get("mobile")), "Mobile Number")
    fill_and_verify(page, "input[name='ctl00$cphContent$ftxtInsrEmail']", sval(row.get("email")), "Email ID")
    fill_and_verify(page, "input[name='ctl00$cphContent$fdtpPolFmDt$fdtpPolFmDt_rtxtDate']", sval(row.get("policy_start_date")), "Policy From Date")
    click_anywhere_to_close_overlay(page)
    #fill_and_blur(page, "input[name='ctl00$cphContent$fdtpVehRegDate$fdtpVehRegDate_rtxtDate']", sval(row.get("vehicle_registration_date")), "Vehicle Registration Date")

    
    click_anywhere_to_close_overlay(page)
    
    fill_and_verify(page, "input[name='ctl00$cphContent$ftxtEmiratesID']", sval(row.get("emirates_id")), "Emirates ID")
    # select_place_of_birth(page, "India")
    fill_and_verify(page, "input[name='ctl00$cphContent$ftxtAddress']", sval(row.get("address")), "Address")
    
    # # --- Middle Section (New Fields from Java Flow) ---
    #select_bootstrap_visible_menu(page, "button[data-id='ctl00_cphContent_fddlRiskRating']", sval(row.get("risk_rating")), search_index=9)
    # select_bootstrap_visible_menu(page, "button[data-id='ctl00_cphContent_fddlSourceofIncome']", sval(row.get("profession")), search_index=11)

    # --- Vehicle Section ---
    fill_and_blur(page, "input[name='ctl00$cphContent$ftxtChassisNo']", sval(row.get("chassis_no")), "Chassis No")
    fill_and_blur(page, "input[name='ctl00$cphContent$ftxtEngineNo']", sval(row.get("engine_no")), "Engine No")
    select_color(page, sval(row.get("body_color")))
    fill_and_blur(page, "input[name='ctl00$cphContent$fdpVehRegDate$fdpVehRegDate_rtxtDate']", sval(row.get("vehicle_registration_date")), "Vehicle Registration Date")
    fill_and_blur(page, "input[name='ctl00$cphContent$ftxtWeightEmpty']", sval(row.get("weight_empty")), "Weight Empty")
    fill_and_blur(page, "input[name='ctl00$cphContent$ftxtWeightFull']", sval(row.get("weight_full")), "Weight Full")

    # ---------- Claim Free Years (moved here — after all postback fields) ----------
    claim_free_years_value = sval(row.get("claim_free_years", "0-0"))
    print(f"[LOG] Setting Claim Free Years (post-postback position)")
    if not set_claim_free_years(page, claim_free_years_value):
        print(f"[WARN] Claim Free Years could not be set on first attempt, retrying...")
        set_claim_free_years(page, claim_free_years_value)

    # ---------- 4. Final Verification and Submission ----------
    verify_and_refill_critical_fields(page, row)

    print("[LOG] Finalizing quotation...")
    click_safely(page.locator("input[name='ctl00$cphContent$fbtnStep1']"), "Calculate Premium (Step 1)")
    wait_idle(page, 600)
    handle_success_modal_if_any(page)
    check_error_modal(page)

    plan_radio = page.locator("input#ctl00_cphContent_rbSelectPlan_10001")
    if plan_radio.count():
        plan_radio.click()
        print("[OK]  Plan selected: 10001")

    btn_step2 = page.locator("input[name='ctl00$cphContent$fbtnStep2']")
    expect(btn_step2).to_be_enabled(timeout=15000)
    btn_step2.click()
    wait_idle(page, 800)
    handle_success_modal_if_any(page)
    check_error_modal(page)
    print("[OK]  Saved & Issued Quotation (Step 2)")

    quote_pdf_path = download_quote_pdf_from_popup(page, artifacts_dir, rid)

    shot = os.path.join(artifacts_dir, f"{rid}_{int(time.time())}_SUCCESS.png")
    page.screenshot(path=shot, full_page=True)

    return {"screenshot": shot, "quote_pdf": quote_pdf_path or ""}
