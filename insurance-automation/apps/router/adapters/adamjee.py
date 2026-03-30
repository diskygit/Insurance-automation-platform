from ..common.normalizers import sval, normalize_mobile_uae, format_eid, as_date

NATIONALITY_MAP = {
    "emirates": "United Arab Emirates",
    "uae": "United Arab Emirates",
}

def get_adamjee_nationality(db_nationality: str) -> str:
    if not db_nationality:
        return "India"
    normalized = db_nationality.lower().strip()
    return NATIONALITY_MAP.get(normalized, db_nationality)

def payload_from_db(row: dict, docs: dict, cfg: dict, artifacts_dir: str) -> dict:
    nationality = get_adamjee_nationality(sval(row.get("nationality")))
    
    return {
        # --- Base / Login ---
        "base_url": cfg.get("base_url") or sval(row.get("adamjee_base_url")),
        "username": cfg.get("username"),
        "password": cfg.get("password"),

        # --- Policy Details (Top Section) ---
        "registration_place": sval(row.get("registration_place") or "Dubai"),
        "tcf_no": sval(row.get("tcf_number")),
        "insured_name": sval(row.get("full_name")),
        "license_no": sval(row.get("license_number")),
        "license_issue_date": as_date(row.get("license_issue_date")),
        "license_expiry_date": as_date(row.get("license_expiry_date")),
        "claim_free_years": sval(row.get("claim_free_years") or "0-0"),
        "dob": as_date(row.get("dob")),
        "nationality": nationality,
        "mobile": normalize_mobile_uae(row.get("mobile")),
        "email": sval(row.get("email")),
        "policy_start_date": as_date(row.get("policy_start_date")),
        "emirates_id": format_eid(row.get("emirates_id")),
        "place_of_birth": sval(row.get("place_of_birth") or "India"),

        # --- New Customer Details (Middle Section) ---
        "risk_rating": sval(row.get("risk_rating") or "Standard"),
        "address": sval(row.get("address")),
        "profession": sval(row.get("profession") or "Manager"),
        "is_pep": sval(row.get("is_pep") or "No"),
        "is_high_net_worth": sval(row.get("is_high_net_worth") or "No"),
        "is_us_resident": sval(row.get("is_us_resident") or "No"),

        # --- Vehicle Details ---
        "chassis_no": sval(row.get("chassis_no")),
        "engine_no": sval(row.get("engine_number")),
        "body_color": sval(row.get("vehicle_color") or "BIEGE"),
        "weight_empty": sval(row.get("weight_empty") or "1500"),
        "weight_full": sval(row.get("weight_full") or "3500"),
        "vehicle_registration_date": sval(row.get("first_reg_date") or "20/12/2021"),

        # --- New Cover Details ---
        "agency_repair": sval(row.get("agency_repair") or "No"),
        "dyna_trade": sval(row.get("dyna_trade") or "No"),
        "rent_a_car": sval(row.get("rent_a_car") or "No"),

        # artifacts + id
        "record_id": sval(row.get("id") or "quote"),
        "artifacts_dir": artifacts_dir,

        # --- Document Paths ---
        "doc_mulkiya": docs.get("mulkiya_front"),
        "doc_license": docs.get("dl_front"),
        "doc_eid": docs.get("eid_front"),
    }