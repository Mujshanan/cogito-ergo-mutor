#!/usr/bin/env python3
"""Reproduce engine/solar_mlp_weights.json (NumPy, seed 42)."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
LABELS=("AURORA","SURGE","MEMINI","REDEO","VESPER","NOX")
def example(day,hour):
    lat=np.deg2rad(15.5)
    decl=np.deg2rad(23.44)*np.sin(2*np.pi*(284+day)/365.2422)
    ha=np.deg2rad(15*(hour-12))
    x=np.array([np.sin(ha),np.cos(ha),np.sin(decl),np.cos(decl)])
    sin_alt=np.sin(lat)*np.sin(decl)+np.cos(lat)*np.cos(decl)*np.cos(ha)
    elevation=np.rad2deg(np.arcsin(np.clip(sin_alt,-1,1)))
    centers=(-4,65,35,10,-4,-25)
    scores=np.array([-.5*((elevation-c)/9.0)**2 for c in centers])
    scores[0]+=1.5 if ha<0 else -2.0
    scores[4]+=1.5 if ha>=0 else -2.0
    target=np.exp(scores-scores.max()); target/=target.sum()
    return x,target

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--output",type=Path,default=ROOT/"engine/solar_mlp_weights.json")
    ap.add_argument("--epochs",type=int,default=2500); args=ap.parse_args()
    rng=np.random.default_rng(42); samples=[example(day,float(hour)) for day in range(1,366) for hour in np.linspace(0,23.75,48)]
    X=np.stack([s[0] for s in samples]); Y=np.stack([s[1] for s in samples])
    w1=rng.normal(0,.35,(4,16)); b1=np.zeros(16); w2=rng.normal(0,.25,(16,6)); b2=np.zeros(6)
    params=[w1,b1,w2,b2]; m=[np.zeros_like(p) for p in params]; v=[np.zeros_like(p) for p in params]
    for step in range(1,args.epochs+1):
        h=np.tanh(X@w1+b1); z=h@w2+b2; z-=z.max(axis=1,keepdims=True)
        p=np.exp(z); p/=p.sum(axis=1,keepdims=True); dz=(p-Y)/len(X)
        dh=dz@w2.T; dz1=dh*(1-h*h)
        grads=[X.T@dz1,dz1.sum(axis=0),h.T@dz,dz.sum(axis=0)]
        for i,(param,grad) in enumerate(zip(params,grads)):
            m[i]=.9*m[i]+.1*grad; v[i]=.999*v[i]+.001*grad*grad
            param-=.025*(m[i]/(1-.9**step))/(np.sqrt(v[i]/(1-.999**step))+1e-8)
    payload={"schema":"sentient-solar-mlp-weights-v1","model_id":"solar_mlp_4x16x6_v1",
      "architecture":[4,16,6],"seed":42,
      "location":{"name":"Khartoum","latitude_deg":15.5,"longitude_deg":32.56},
      "features":["sin_hour_angle","cos_hour_angle","sin_solar_declination","cos_solar_declination"],
      "activation_hidden":"tanh","activation_output":"softmax",
      "training":{"samples":len(X),"days":365,"samples_per_day":48,"epochs":args.epochs,
        "optimizer":"Adam","learning_rate":.025,"target":"solar_elevation_gaussian_soft_labels_sigma_9deg_with_dawn_dusk_split"},
      "weights":{"w1":w1.tolist(),"b1":b1.tolist(),"w2":w2.tolist(),"b2":b2.tolist()}}
    args.output.write_text(json.dumps(payload,indent=2,sort_keys=True)+"\n")
    print(args.output)

if __name__=="__main__": main()
