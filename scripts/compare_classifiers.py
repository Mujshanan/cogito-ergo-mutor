#!/usr/bin/env python3
"""Annual Gaussian-rule versus solar-MLP comparison and fixed night check."""
from __future__ import annotations
import argparse, json, math, sys
from datetime import date, timedelta
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine.classifier import gaussian_hour, solar_mlp, legacy_synthetic_softmax, STATE_ORDER

def js_divergence(pmap,qmap):
    p=[pmap[s] for s in STATE_ORDER]; q=[qmap[s] for s in STATE_ORDER]
    m=[(a+b)/2 for a,b in zip(p,q)]
    def kl(a,b): return sum(x*math.log2(x/y) for x,y in zip(a,b) if x>0)
    return 0.5*kl(p,m)+0.5*kl(q,m)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--year",type=int,default=2026)
    ap.add_argument("--hour",type=float,default=18.5,help="Fixed local hour; default 18:30")
    ap.add_argument("--night-date",default="2026-12-13")
    ap.add_argument("--night-time",default="20:19")
    ap.add_argument("--output-dir",type=Path,default=ROOT/"build")
    args=ap.parse_args()
    args.output_dir.mkdir(parents=True,exist_ok=True)
    start=date(args.year,1,1); stop=date(args.year+1,1,1)
    rows=[]; agree=0; divergences=[]
    d=start
    while d<stop:
        doy=d.timetuple().tm_yday
        rule=gaussian_hour(args.hour); solar=solar_mlp(doy,args.hour)
        same=rule["chosen_state"]==solar["chosen_state"]
        agree+=int(same); div=js_divergence(rule["probabilities"],solar["probabilities"])
        divergences.append(div)
        rows.append({"date":d.isoformat(),"day_of_year":doy,
          "rule_state":rule["chosen_state"],"solar_state":solar["chosen_state"],
          "agreement":same,"js_divergence":div,
          "rule_probabilities":rule["probabilities"],"solar_probabilities":solar["probabilities"]})
        d+=timedelta(days=1)
    total=len(rows)
    metrics={"year":args.year,"timezone":"Africa/Khartoum","fixed_local_time":"18:30",
      "samples":total,"agreement_rate":agree/total,"disagreement_rate":1-agree/total,
      "mean_jensen_shannon_divergence_bits":sum(divergences)/total,
      "interpretation":"Model divergence only; no independent ground-truth accuracy claim."}
    night_date=date.fromisoformat(args.night_date)
    hh,mm=map(int,args.night_time.split(":"))
    hour=hh+mm/60
    doy=night_date.timetuple().tm_yday
    rule=gaussian_hour(hour); solar=solar_mlp(doy,hour)
    tod=hour/24; legacy=legacy_synthetic_softmax(tod,night_date.day/31)
    metrics["night_check"]={"timestamp":f"{night_date.isoformat()}T{args.night_time}:00+02:00",
      "timezone":"Africa/Khartoum","gaussian_rule":rule,"solar_mlp":solar,
      "historical_synthetic_softmax":legacy,
      "disagreement":{"rule_vs_solar":rule["chosen_state"]!=solar["chosen_state"],
       "historical_REDEO_vs_solar_NOX_or_VESPER":
        legacy["chosen_state"]=="REDEO" and solar["chosen_state"] in ("NOX","VESPER")}}
    (args.output_dir/"classifier_comparison.json").write_text(json.dumps(
      {"metrics":metrics,"daily_results":rows},indent=2,sort_keys=True)+"\n")
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise SystemExit("Install matplotlib to render the annual comparison figure") from exc
    index={s:i for i,s in enumerate(STATE_ORDER)}
    x=[date.fromisoformat(r["date"]) for r in rows]
    y_rule=[index[r["rule_state"]] for r in rows]
    y_solar=[index[r["solar_state"]] for r in rows]
    fig,ax=plt.subplots(figsize=(13,4.8))
    ax.step(x,y_rule,where="mid",label="Gaussian hour rule",linewidth=1.5)
    ax.step(x,y_solar,where="mid",label="Solar MLP (4–16–6)",linewidth=1.5)
    for i,r in enumerate(rows):
        if not r["agreement"]: ax.axvspan(x[i],x[i]+timedelta(days=1),alpha=.10)
    ax.set_yticks(range(6),STATE_ORDER); ax.set_xlim(x[0],x[-1])
    ax.set_xlabel("Date in "+str(args.year)); ax.set_ylabel("Selected manuscript state")
    ax.set_title("Rule-versus-model divergence at 18:30 Africa/Khartoum")
    ax.grid(axis="y",alpha=.25); ax.legend(loc="upper right")
    fig.tight_layout(); fig.savefig(args.output_dir/"rule_vs_solar_annual.png",dpi=180)
    plt.close(fig)
    print(json.dumps(metrics,indent=2,sort_keys=True))

if __name__=="__main__": main()
