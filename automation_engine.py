"""Rule-based ticket routing and SLA monitoring; no external actions are executed."""
from pathlib import Path
from typing import Any
import pandas as pd

REQUIRED_COLUMNS = {"ticket_id","created_at","subject","description","channel","customer_tier","ticket_age_minutes","status"}
SLA_MINUTES = {"Urgent":60,"High":240,"Medium":720,"Low":1440}
TEAM_KEYWORDS = {
    "Security & Trust":("phishing","account takeover","security","fraud","exposed"),
    "Platform Support":("outage","login","access","system down","error","api"),
    "Payments":("payment","refund","invoice","charge","billing","subscription"),
    "Customer Care":("delivery","order","profile","question")
}

def validate_ticket_frame(frame: pd.DataFrame) -> list[str]:
    errors=[]
    missing=sorted(REQUIRED_COLUMNS-set(frame.columns))
    if missing: return [f"Missing required columns: {', '.join(missing)}"]
    if frame.ticket_id.isna().any(): errors.append("ticket_id contains blank values")
    if frame.ticket_id.duplicated().any(): errors.append("ticket_id contains duplicate values")
    ages=pd.to_numeric(frame.ticket_age_minutes,errors="coerce")
    if ages.isna().any(): errors.append("ticket_age_minutes must contain numeric values")
    elif (ages<0).any(): errors.append("ticket_age_minutes cannot be negative")
    if not set(frame.status.dropna().astype(str).str.lower()).issubset({"open","pending","closed"}):
        errors.append("status must be Open, Pending, or Closed")
    return errors

def classify_priority(row: pd.Series | dict[str,Any]) -> str:
    text=f"{row.get('subject','')} {row.get('description','')}".lower()
    tier=str(row.get("customer_tier","")).lower(); age=float(row.get("ticket_age_minutes",0) or 0)
    if any(t in text for t in ("security breach","account takeover","data exposed","system-wide outage","fraud")): return "Urgent"
    if any(t in text for t in ("cannot log in","service down","payment failed","locked out")) or (tier=="enterprise" and age>=180): return "High"
    if tier in {"enterprise","business"} or age>=360: return "Medium"
    return "Low"

def assign_team(row: pd.Series | dict[str,Any]) -> str:
    text=f"{row.get('subject','')} {row.get('description','')}".lower()
    for team,keywords in TEAM_KEYWORDS.items():
        if any(k in text for k in keywords): return team
    return "Customer Care"

def _review_gate(row):
    text=f"{row.get('subject','')} {row.get('description','')}".lower()
    if any(t in text for t in ("security breach","account takeover","data exposed","fraud")):
        return True,"Sensitive security or fraud language: human review required"
    if "legal" in text or "regulator" in text: return True,"Potential legal or regulatory issue: human review required"
    return False,"No special review trigger detected by sample rules"

def process_tickets(frame: pd.DataFrame) -> pd.DataFrame:
    errors=validate_ticket_frame(frame)
    if errors: raise ValueError("; ".join(errors))
    result=frame.copy()
    result["priority"]=result.apply(classify_priority,axis=1)
    result["assigned_team"]=result.apply(assign_team,axis=1)
    result["sla_target_minutes"]=result.priority.map(SLA_MINUTES)
    result["sla_status"]=result.apply(lambda r:"Closed" if str(r.status).lower()=="closed" else ("Breached" if float(r.ticket_age_minutes)>=r.sla_target_minutes else ("At risk" if float(r.ticket_age_minutes)>=.75*r.sla_target_minutes else "On track")),axis=1)
    gates=result.apply(_review_gate,axis=1)
    result["requires_human_review"]=[g[0] for g in gates]
    result["review_reason"]=[g[1] for g in gates]
    result["recommended_next_action"]=result.apply(lambda r:"Escalate to human incident lead" if r.requires_human_review else ("Page queue lead and contact customer" if r.sla_status=="Breached" else ("Prioritise next in queue" if r.sla_status=="At risk" else "Add to assigned queue")),axis=1)
    result["automation_status"]=result.requires_human_review.map({True:"Awaiting human approval",False:"Recommendation generated"})
    result["audit_rule"]="priority + keyword routing + SLA threshold v1"
    return result

def load_sample_data(path=None):
    file_path=Path(path) if path else Path(__file__).parent/"data"/"incoming_tickets.csv"
    return pd.read_csv(file_path)
