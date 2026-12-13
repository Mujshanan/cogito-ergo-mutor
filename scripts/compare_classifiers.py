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

def report_result(result):
    return {**result,
      "probabilities":{k:round(v,3) for k,v in result["probabilities"].items()},
      "blended_parameters":{k:round(v,3) for k,v in result["blended_parameters"].items()}}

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
          "agreement":same,"js_divergence":round(div,3),
          "rule_probabilities":{k:round(v,3) for k,v in rule["probabilities"].items()},
          "solar_probabilities":{k:round(v,3) for k,v in solar["probabilities"].items()}})
        d+=timedelta(days=1)
    total=len(rows)
    metrics={"year":args.year,"timezone":"Africa/Khartoum","fixed_local_time":"18:30",
      "samples":total,"agreement_rate":round(agree/total,3),"disagreement_rate":round(1-agree/total,3),
      "mean_jensen_shannon_divergence_bits":round(sum(divergences)/total,3),
      "interpretation":"Model divergence only; no independent ground-truth accuracy claim."}
    night_date=date.fromisoformat(args.night_date)
    hh,mm=map(int,args.night_time.split(":"))
    hour=hh+mm/60
    doy=night_date.timetuple().tm_yday
    rule=gaussian_hour(hour); solar=solar_mlp(doy,hour)
    tod=hour/24; legacy=legacy_synthetic_softmax(tod,night_date.day/31)
    legacy_report={**legacy,"probabilities":{k:round(v,3) for k,v in legacy["probabilities"].items()}}\n    metrics["night_check"]={"timestamp":f"{night_date.isoformat()}T{args.night_time}:00+02:00",
      "timezone":"Africa/Khartoum","gaussian_rule":report_result(rule),"solar_mlp":report_result(solar),
      "historical_synthetic_softmax":legacy_report,
      "disagreement":{"rule_vs_solar":rule["chosen_state"]!=solar["chosen_state"],
       "historical_REDEO_vs_solar_NOX_or_VESPER":
        legacy["chosen_state"]=="REDEO" and solar["chosen_state"] in ("NOX","VESPER")}}
    (args.output_dir/"classifier_comparison.json").write_text(json.dumps(
      {"metrics":metrics,"daily_results":rows},indent=2,sort_keys=True)+"\n")
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise SystemExit("Install matplotlib to render the annual comparison figure") from exc
    x=[date.fromisoformat(r["date"]) for r in rows]
    y_js=[r["js_divergence"] for r in rows]
    fig,ax=plt.subplots(figsize=(13,4.8))
    ax.plot(x,y_js,linewidth=1.6,label="Jensen–Shannon divergence")
    ax.set_xlim(x[0],x[-1])
    ax.set_xlabel("Date in "+str(args.year))
    ax.set_ylabel("Jensen–Shannon divergence (bits)")
    ax.set_title("Gaussian-rule versus solar-MLP probability divergence at 18:30 Africa/Khartoum")
    ax.grid(alpha=.25); ax.legend(loc="upper right")
    fig.tight_layout(); fig.savefig(args.output_dir/"rule_vs_solar_annual.png",dpi=180)
    plt.close(fig)
    print(json.dumps(metrics,indent=2,sort_keys=True))

if __name__=="__main__": main()
