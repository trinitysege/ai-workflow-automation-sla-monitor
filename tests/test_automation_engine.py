import pandas as pd
import pytest
from automation_engine import assign_team, load_sample_data, process_tickets, validate_ticket_frame

def ticket(**overrides):
    row={"ticket_id":"T-9001","created_at":"2025-01-01 10:00:00","subject":"General question","description":"Need help with profile","channel":"Email","customer_tier":"Standard","ticket_age_minutes":20,"status":"Open"}
    row.update(overrides); return row

def test_security_ticket_is_urgent_and_held_for_review():
    row=process_tickets(pd.DataFrame([ticket(subject="Security breach",description="Customer data exposed")])).iloc[0]
    assert row.priority=="Urgent" and row.assigned_team=="Security & Trust"
    assert bool(row.requires_human_review) and row.automation_status=="Awaiting human approval"

def test_payment_ticket_routes_to_payments():
    assert assign_team(ticket(subject="Refund request"))=="Payments"

def test_sla_breach_is_flagged():
    row=process_tickets(pd.DataFrame([ticket(subject="Cannot log in",ticket_age_minutes=300)])).iloc[0]
    assert row.sla_status=="Breached"

def test_duplicate_ids_fail_validation():
    frame=pd.DataFrame([ticket(),ticket(ticket_id="T-9001")])
    assert any("duplicate" in e for e in validate_ticket_frame(frame))
    with pytest.raises(ValueError): process_tickets(frame)

def test_sample_dataset_runs_without_record_loss():
    sample=load_sample_data(); result=process_tickets(sample)
    assert len(result)==len(sample)
    assert {"priority","assigned_team","sla_status","audit_rule"}.issubset(result.columns)
