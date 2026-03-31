#!/usr/bin/env python3
"""
Meta Ads Audit Data Fetcher
Run this locally: python3 meta_audit_fetch.py
Outputs: meta_audit_data.json (paste contents back to Claude for analysis)
"""

import json
import urllib.request
import urllib.parse
from datetime import datetime, timedelta

# ── Credentials ──────────────────────────────────────────────────────────────
TOKEN     = "EAAUVUBBLYtIBQ6TgF6V6lDdbOZBLIt6w0JpafKHnIjfmU4JPR8rhLpz5SUiHHZCgR9xZCQJXVap19ixJfLVKzrcVIOCzK13ucbsjSp6fem7hO1gkmZAtyKs7KI1ewiV2cK7uSSayokqJ0DtBZB4y9mLxsWN4IOZBo07stTaLrD38fBE1cPyUCFoLBPJLX241Sz"
ACCOUNT   = "act_481701401676639"
BASE      = "https://graph.facebook.com/v19.0"

# Date ranges
TODAY     = datetime.now().strftime("%Y-%m-%d")
D7        = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
D30       = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
D14       = (datetime.now() - timedelta(days=14)).strftime("%Y-%m-%d")

# ── Helpers ───────────────────────────────────────────────────────────────────
def get(path, params=None):
    p = {"access_token": TOKEN}
    if params:
        p.update(params)
    url = f"{BASE}/{path}?{urllib.parse.urlencode(p)}"
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.loads(r.read())
    except Exception as e:
        return {"error": str(e)}

def get_paged(path, params=None, max_pages=5):
    results = []
    data = get(path, params)
    if "error" in data:
        return data
    results.extend(data.get("data", []))
    page = 1
    while "paging" in data and "next" in data["paging"] and page < max_pages:
        try:
            with urllib.request.urlopen(data["paging"]["next"], timeout=30) as r:
                data = json.loads(r.read())
            results.extend(data.get("data", []))
            page += 1
        except:
            break
    return results

# ── Insight fields ────────────────────────────────────────────────────────────
INSIGHT_FIELDS = ",".join([
    "impressions", "clicks", "spend", "ctr", "cpc", "cpm",
    "reach", "frequency", "actions", "cost_per_action_type",
    "purchase_roas", "conversions", "conversion_values",
    "objective", "campaign_name", "adset_name", "ad_name",
])

# ── 1. Account Overview ───────────────────────────────────────────────────────
print("Fetching account overview...")
account = get(ACCOUNT, {
    "fields": "name,account_status,currency,timezone_name,amount_spent,balance,business,funding_source_details"
})

# ── 2. Campaigns ──────────────────────────────────────────────────────────────
print("Fetching campaigns...")
campaigns = get_paged(f"{ACCOUNT}/campaigns", {
    "fields": "id,name,status,objective,buying_type,budget_rebalance_flag,"
              "daily_budget,lifetime_budget,bid_strategy,start_time,stop_time,"
              "special_ad_categories,special_ad_category",
    "limit": 100
})

# Campaign insights — last 30 days
print("Fetching campaign insights (30d)...")
campaign_insights_30d = get_paged(f"{ACCOUNT}/insights", {
    "fields": INSIGHT_FIELDS,
    "level": "campaign",
    "time_range": json.dumps({"since": D30, "until": TODAY}),
    "limit": 100
})

# Campaign insights — last 7 days
print("Fetching campaign insights (7d)...")
campaign_insights_7d = get_paged(f"{ACCOUNT}/insights", {
    "fields": INSIGHT_FIELDS,
    "level": "campaign",
    "time_range": json.dumps({"since": D7, "until": TODAY}),
    "limit": 100
})

# ── 3. Ad Sets ────────────────────────────────────────────────────────────────
print("Fetching ad sets...")
adsets = get_paged(f"{ACCOUNT}/adsets", {
    "fields": "id,name,status,campaign_id,daily_budget,lifetime_budget,"
              "bid_amount,bid_strategy,billing_event,optimization_goal,"
              "targeting,learning_phase_info,budget_remaining,"
              "start_time,end_time,destination_type,promoted_object",
    "limit": 100
})

# Ad set insights — last 30 days
print("Fetching ad set insights (30d)...")
adset_insights_30d = get_paged(f"{ACCOUNT}/insights", {
    "fields": INSIGHT_FIELDS,
    "level": "adset",
    "time_range": json.dumps({"since": D30, "until": TODAY}),
    "limit": 100
})

# Ad set insights — last 7 days (for frequency check)
print("Fetching ad set insights (7d)...")
adset_insights_7d = get_paged(f"{ACCOUNT}/insights", {
    "fields": INSIGHT_FIELDS + ",frequency",
    "level": "adset",
    "time_range": json.dumps({"since": D7, "until": TODAY}),
    "limit": 100
})

# ── 4. Ads ────────────────────────────────────────────────────────────────────
print("Fetching ads...")
ads = get_paged(f"{ACCOUNT}/ads", {
    "fields": "id,name,status,adset_id,campaign_id,creative{id,name,object_type,"
              "thumbnail_url,video_id,image_url,body,title,call_to_action_type},"
              "effective_status,review_feedback",
    "limit": 100
})

# Ad insights — last 30 days (for creative fatigue: CTR trend)
print("Fetching ad-level insights (30d)...")
ad_insights_30d = get_paged(f"{ACCOUNT}/insights", {
    "fields": "ad_id,ad_name,adset_id,impressions,clicks,ctr,spend,frequency",
    "level": "ad",
    "time_range": json.dumps({"since": D30, "until": TODAY}),
    "limit": 200
})

# Ad insights — last 14 days (for fatigue comparison)
print("Fetching ad-level insights (14d)...")
ad_insights_14d = get_paged(f"{ACCOUNT}/insights", {
    "fields": "ad_id,ad_name,adset_id,impressions,clicks,ctr,spend,frequency",
    "level": "ad",
    "time_range": json.dumps({"since": D14, "until": TODAY}),
    "limit": 200
})

# ── 5. Pixels ─────────────────────────────────────────────────────────────────
print("Fetching pixels...")
pixels = get_paged(f"{ACCOUNT}/adspixels", {
    "fields": "id,name,code,last_fired_time,is_consolidated_container,"
              "owner_business,creation_time",
    "limit": 10
})

# Pixel stats (event counts)
pixel_stats = []
for px in (pixels if isinstance(pixels, list) else []):
    pid = px.get("id")
    if pid:
        print(f"Fetching pixel stats for {pid}...")
        stats = get(f"{pid}/stats", {
            "start_time": int((datetime.now() - timedelta(days=7)).timestamp()),
            "aggregation": "event",
        })
        pixel_stats.append({"pixel_id": pid, "stats": stats})

# ── 6. Custom Audiences ───────────────────────────────────────────────────────
print("Fetching custom audiences...")
audiences = get_paged(f"{ACCOUNT}/customaudiences", {
    "fields": "id,name,subtype,approximate_count,data_source,retention_days,"
              "lookalike_spec,time_updated",
    "limit": 100
})

# ── 7. Connected Instagram + Facebook Pages ───────────────────────────────────
print("Fetching connected pages...")
pages = get(f"{ACCOUNT}/promoted_objects", {
    "fields": "page_id,pixel_id,application_id"
})

# ── 8. Account-level insights breakdown ───────────────────────────────────────
print("Fetching account insights by placement (30d)...")
placement_insights = get_paged(f"{ACCOUNT}/insights", {
    "fields": "impressions,clicks,spend,ctr,cpm,reach,frequency,purchase_roas",
    "level": "account",
    "breakdowns": "publisher_platform,platform_position",
    "time_range": json.dumps({"since": D30, "until": TODAY}),
    "limit": 100
})

print("Fetching account insights by age/gender (30d)...")
demo_insights = get_paged(f"{ACCOUNT}/insights", {
    "fields": "impressions,clicks,spend,ctr,cpm,reach,actions",
    "level": "account",
    "breakdowns": "age,gender",
    "time_range": json.dumps({"since": D30, "until": TODAY}),
    "limit": 100
})

# ── 9. Assemble output ────────────────────────────────────────────────────────
output = {
    "fetched_at": datetime.now().isoformat(),
    "date_ranges": {"7d": [D7, TODAY], "14d": [D14, TODAY], "30d": [D30, TODAY]},
    "account": account,
    "campaigns": campaigns,
    "campaign_insights_30d": campaign_insights_30d,
    "campaign_insights_7d": campaign_insights_7d,
    "adsets": adsets,
    "adset_insights_30d": adset_insights_30d,
    "adset_insights_7d": adset_insights_7d,
    "ads": ads,
    "ad_insights_30d": ad_insights_30d,
    "ad_insights_14d": ad_insights_14d,
    "pixels": pixels,
    "pixel_stats": pixel_stats,
    "custom_audiences": audiences,
    "pages": pages,
    "placement_insights": placement_insights,
    "demo_insights": demo_insights,
}

out_file = "meta_audit_data.json"
with open(out_file, "w") as f:
    json.dump(output, f, indent=2)

print(f"\nDone! Data saved to: {out_file}")
print(f"File size: {len(json.dumps(output)) / 1024:.1f} KB")
print("\nPaste the contents of meta_audit_data.json back to Claude to run the audit.")
