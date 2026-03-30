# replace imports
import os, json, yaml, time, importlib
from pathlib import Path
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

# DB helpers now MySQL:
from .common.db import (
    get_one_pending, get_docs, get_cfg,
    create_run, add_event, add_artifact, finish_run, set_lead_status
)
from .adapters import adamjee as A_ADJ, alsagr as A_ALS, methaq as A_MET, dni as A_DNI

HERE = Path(__file__).parent
ROOT = HERE.parent.parent

# load both envs if present
load_dotenv(ROOT / ".env")
load_dotenv(HERE / "config" / ".env")

def read_yaml(p: Path):
    if not p.exists(): return {}
    with open(p, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}

def ensure_dir(p: Path):
    p.mkdir(parents=True, exist_ok=True)

def resolve_under_root(path_like: str) -> Path:
    p = Path(path_like)
    return p if p.is_absolute() else (ROOT / p).resolve()

def main():
    app_cfg = read_yaml(HERE / "config" / "app.yml")
    ins_cfg_yaml = read_yaml(HERE / "config" / "insurers.yml")

    # fetch the next READY lead
    lead = get_one_pending(None)
    if not lead:
        print("No READY leads. Exiting.")
        return
    
    set_lead_status(None, lead["id"], "IN_PROGRESS", "Starting automation")

    insurer = (lead.get("insurer") or "").lower().strip()
    if insurer == "alsagar":
        insurer = "alsagr"

    cfg_db = get_cfg(None, insurer) or {}
    cfg_yaml = (ins_cfg_yaml.get(insurer) or {})
    cfg = {**cfg_yaml, **cfg_db}

    # inject creds from environment if present
    env_user = os.getenv(f"{insurer.upper()}_USER")
    env_pass = os.getenv(f"{insurer.upper()}_PASS")
    if env_user: cfg["username"] = env_user
    if env_pass: cfg["password"] = env_pass

    # --- documents: normalize keys & absolutize ---
    docs_rel = get_docs(None, lead["id"])            # returns normalized keys (eid_front, dl_back, ...)
    correct_doc_root = str(ROOT).replace("insurance-automation", "insurance-chatbot-Final")   
    docs_abs = {k: str(Path(correct_doc_root) / v).replace("\\", "/") for k, v in docs_rel.items()}
    print(f"[DEBUG] Absolute document paths: {docs_abs}")

    # artifacts dir per run
    artifacts_root = resolve_under_root(os.getenv("ARTIFACTS_BASE", app_cfg.get("artifacts_root", "artifacts")))
    run_dir = artifacts_root / f"{lead['id']}_{int(time.time())}"
    ensure_dir(run_dir)

    run_id = create_run(None, lead, str(run_dir))
    add_event(None, run_id, "ROUTER", "ROUTER_START", "IN_PROGRESS", json.dumps({"insurer": insurer}))

    # choose adapter + runner signature
    if insurer == "adamjee":
        payload = A_ADJ.payload_from_db(lead, docs_abs, cfg, str(run_dir))
        run_mod, run_fun, sig = "insurer_adamjee", "run_adamjee_flow", ("page", "payload", "artifacts")
    elif insurer == "alsagr":
        payload = A_ALS.payload_from_db(lead, docs_abs, cfg, str(run_dir))
        run_mod, run_fun, sig = "insurer_alsagr", "run_alsagr_flow", ("page", "payload", "artifacts")
    elif insurer == "methaq":
        payload = A_MET.payload_from_db(lead, docs_abs, cfg)
        run_mod, run_fun, sig = "insurer_methaq", "run_methaq_flow", ("page", "payload", "artifacts")
    elif insurer == "dni":
        payload = A_DNI.payload_from_db(lead, docs_abs, cfg)
        run_mod, run_fun, sig = "insurer_dni", "run_dni_flow", ("page", "payload", "artifacts")
    else:
        set_lead_status(None, lead["id"], "FAILED", f"Unsupported insurer: {insurer}")
        finish_run(None, run_id, "FAILED")
        return

    add_event(None, run_id, "ADAPTER", "DISPATCHED", "SUCCESS", json.dumps({"keys": list(payload.keys())[:10]}))

    cfg['artifacts_dir'] = str(run_dir)

    # --- browser + run (unchanged) ---
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=bool(cfg.get("headless", False)),
            slow_mo=int(cfg.get("slow_mo_ms", 0))
        )
        context = browser.new_context(
            viewport={"width": int(cfg.get("viewport_w", 1600)), "height": int(cfg.get("viewport_h", 720))},
            accept_downloads=bool(cfg.get("accept_downloads", 1)),
            ignore_https_errors=True,
        )
        page = context.new_page()
        page.set_default_timeout(int(cfg.get("timeout_ms", 60000)))
      #  page.set_viewport_size({'width': 1280, 'height': 720}) 

        try:
            add_event(None, run_id, "RUNNER", "RUNNER_START", "IN_PROGRESS", insurer)

            mod = importlib.import_module(f".insurers.{run_mod}", package=__package__)
            func = getattr(mod, run_fun)

            if sig == ("page", "payload", "artifacts"):
                outcome = func(page, payload, str(run_dir))
            elif sig == ("page", "cfg", "payload"):
                outcome = func(page, cfg, payload)
            elif sig == ("page", "payload"):
                (Path.cwd() / "artifacts").mkdir(exist_ok=True)
                outcome = func(page, payload)
            else:
                raise RuntimeError("Bad runner signature mapping")

            if isinstance(outcome, dict):
                shot = outcome.get("screenshot")
                pdf  = outcome.get("quote_pdf")
                if shot: add_artifact(None, run_id, "screenshot", shot)
                if pdf:  add_artifact(None, run_id, "pdf", pdf)

            add_event(None, run_id, "RUNNER", "FINISHED", "SUCCESS")
            set_lead_status(None, lead["id"], "COMPLETED", "Run complete")
            finish_run(None, run_id, "SUCCESS")

        except Exception as e:
            add_event(None, run_id, "RUNNER", "FAILED", "FAILED", f"{type(e).__name__}: {e}")
            try:
                fail_shot = str(run_dir / f"{lead['id']}_FAIL.png")
                page.screenshot(path=fail_shot, full_page=True)
                add_artifact(None, run_id, "screenshot", fail_shot, "failure")
            except Exception:
                pass
            set_lead_status(None, lead["id"], "FAILED", str(e))
            finish_run(None, run_id, "FAILED")
        finally:
            context.close()
            browser.close()

if __name__ == "__main__":
    main()