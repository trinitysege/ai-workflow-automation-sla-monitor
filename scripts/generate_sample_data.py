"""Regenerate the 48-row deterministic synthetic ticket dataset."""
import csv
from pathlib import Path
CASES=[
("Security breach notification","Customer reports account takeover and data exposed","Enterprise"),
("Cannot log in","Service down after password reset; user locked out","Business"),
("Refund request","Duplicate charge on monthly invoice","Standard"),
("API error","Integration returns error after platform update","Business"),
("Delivery status","Customer asks how to track an order","Standard"),
("Billing question","Need clarification on subscription renewal","Enterprise"),
("Possible fraud","Customer disputes unauthorised payment","Standard"),
("Profile update","How do I change my contact details?","Standard"),
("Regulator enquiry","Customer mentions regulator and requests formal response","Business")]
CHANNELS=["Email","Web form","Chat","Phone"]
def main():
    rows=[]
    for i in range(1,49):
        subject,description,tier=CASES[(i-1)%len(CASES)]
        rows.append({"ticket_id":f"OPS-{i:04d}","created_at":f"2025-02-{(i*7)%28+1:02d} {(i*11)%24:02d}:{(i*17)%60:02d}:00","subject":subject,"description":description,"channel":CHANNELS[(i*3)%4],"customer_tier":("Enterprise" if i%6==0 else "Business" if i%4==0 else tier),"ticket_age_minutes":[8,25,55,90,150,210,280,410,650,900,1300,1700][(i*5)%12],"status":"Closed" if i%7==0 else "Pending" if i%5==0 else "Open"})
    out=Path(__file__).resolve().parents[1]/"data"/"incoming_tickets.csv"
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    print(f"Wrote {len(rows)} synthetic tickets to {out}")
if __name__=="__main__": main()
