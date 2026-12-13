"""Six-state deterministic and solar-conditioned manuscript classifiers."""
from __future__ import annotations
import hashlib, json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE_ORDER = ("AURORA", "SURGE", "MEMINI", "REDEO", "VESPER", "NOX")
PROFILES = json.loads((ROOT / "engine/state_profiles.json").read_text())["states"]
WEIGHTS_PATH = ROOT / "engine/solar_mlp_weights.json"
GAUSSIAN_CENTERS = {"AURORA": 6.0, "SURGE": 10.0, "MEMINI": 13.0,
                    "REDEO": 16.0, "VESPER": 19.0, "NOX": 23.0}
GAUSSIAN_SIGMA_HOURS = 2.15
LEGACY_LABELS = ("SURGE", "MEMINI", "REDEO")
LEGACY_TRAINING = ((.05,.10,1),(.15,.25,1),(.25,.80,1),(.35,.20,0),
 (.45,.35,0),(.55,.60,0),(.65,.15,2),(.80,.45,2),(.95,.90,2),
 (.10,.95,1),(.72,.75,2),(.50,.05,0))

def softmax(values):
    peak=max(values); exps=[math.exp(v-peak) for v in values]; total=sum(exps)
    return [v/total for v in exps]

def blend_parameters(probabilities):
    return {key:sum(probabilities[i]*PROFILES[s][key] for i,s in enumerate(STATE_ORDER))
            for key in ("weight","slant","sun_terminal","spacing")}

def result(model_id, probabilities, metadata=None):
    total=sum(probabilities)
    if not math.isfinite(total) or total<=0: raise ValueError("Invalid probability vector")
    p=[v/total for v in probabilities]
    winner=max(range(6),key=p.__getitem__)
    return {"model_id":model_id,"chosen_state":STATE_ORDER[winner],
            "probabilities":dict(zip(STATE_ORDER,p)),
            "blended_parameters":blend_parameters(p),"metadata":metadata or {}}

def gaussian_hour(hour):
    if not 0<=hour<24: raise ValueError("hour must be in [0,24)")
    affinities=[]
    for state in STATE_ORDER:
        d=abs(hour-GAUSSIAN_CENTERS[state]); d=min(d,24-d)
        affinities.append(math.exp(-0.5*(d/GAUSSIAN_SIGMA_HOURS)**2))
    return result("gaussian_hour_v1",affinities,
      {"centers_local_hour":GAUSSIAN_CENTERS,"sigma_hours":GAUSSIAN_SIGMA_HOURS})

def solar_features(day_of_year,hour):
    if not 1<=day_of_year<=366 or not 0<=hour<24: raise ValueError("Invalid solar-model input")
    decl=math.radians(23.44)*math.sin(2*math.pi*(284+day_of_year)/365.2422)
    ha=math.radians(15*(hour-12))
    return [math.sin(ha),math.cos(ha),math.sin(decl),math.cos(decl)]

def solar_elevation(day_of_year,hour,latitude_deg=15.5):
    x=solar_features(day_of_year,hour); decl=math.asin(x[2]); ha=math.atan2(x[0],x[1]); lat=math.radians(latitude_deg)
    q=math.sin(lat)*math.sin(decl)+math.cos(lat)*math.cos(decl)*math.cos(ha)
    return math.degrees(math.asin(max(-1,min(1,q))))

def solar_mlp(day_of_year,hour,weights_path=WEIGHTS_PATH):
    data=json.loads(Path(weights_path).read_text())
    if data["architecture"]!=[4,16,6] or data["model_id"]!="solar_mlp_4x16x6_v1":
        raise ValueError("Unsupported solar MLP")
    x=solar_features(day_of_year,hour); w=data["weights"]
    hidden=[math.tanh(sum(x[i]*w["w1"][i][j] for i in range(4))+w["b1"][j]) for j in range(16)]
    logits=[sum(hidden[i]*w["w2"][i][j] for i in range(16))+w["b2"][j] for j in range(6)]
    return result(data["model_id"],softmax(logits),
      {"seed":data["seed"],"architecture":data["architecture"],"location":data["location"],
       "features":data["features"],"solar_elevation_deg":solar_elevation(day_of_year,hour)})

def legacy_synthetic_softmax(tod,day_fraction):
    """Original twelve-example classifier, retained as a historical baseline."""
    w=[[0.0]*3 for _ in LEGACY_LABELS]
    for _ in range(700):
        g=[[0.0]*3 for _ in LEGACY_LABELS]
        for t,d,y in LEGACY_TRAINING:
            x=(1.0,t,d); p=softmax([sum(a*b for a,b in zip(row,x)) for row in w])
            for k in range(3):
                e=p[k]-(1.0 if k==y else 0.0)
                for j,v in enumerate(x): g[k][j]+=e*v/len(LEGACY_TRAINING)
        for k in range(3):
            for j in range(3): w[k][j]-=.35*g[k][j]
    p=softmax([sum(a*b for a,b in zip(row,(1.0,tod,day_fraction))) for row in w])
    return {"model_id":"synthetic_softmax_v1",
      "chosen_state":LEGACY_LABELS[max(range(3),key=p.__getitem__)],
      "probabilities":dict(zip(LEGACY_LABELS,p)),
      "training_examples":12,"training_data":"synthetic-artwork-corpus",
      "training_data_sha256":hashlib.sha256(json.dumps(LEGACY_TRAINING,separators=(",",":")).encode()).hexdigest()}

def fmt(value):
    return f"{value:.3f}"


# Compatibility adapter for the original three-state production build.
# New six-state editions use gaussian_hour() or solar_mlp() directly.
LABELS = LEGACY_LABELS
GLYPH_PROFILES = {"SURGE": (1.12, 1.06, 0.00),
                  "MEMINI": (0.92, 1.00, 0.00),
                  "REDEO": (1.00, 0.94, 0.12)}
def train(steps=700, rate=0.35):
    """Historical deterministic softmax training weights."""
    w=[[0.0]*3 for _ in LABELS]
    for _ in range(steps):
        g=[[0.0]*3 for _ in LABELS]
        for t,d,y in LEGACY_TRAINING:
            x=(1.0,t,d); p=softmax([sum(a*b for a,b in zip(row,x)) for row in w])
            for k in range(3):
                e=p[k]-(1.0 if k==y else 0.0)
                for j,v in enumerate(x): g[k][j]+=e*v/len(LEGACY_TRAINING)
        for k in range(3):
            for j in range(3): w[k][j]-=rate*g[k][j]
    return w
def predict(tod,day_fraction):
    if not (0.0 <= tod <= 1.0 and 0.0 <= day_fraction <= 1.0):
        raise ValueError("Classifier inputs must be normalized to [0, 1].")
    old=legacy_synthetic_softmax(tod,day_fraction)
    p=old["probabilities"]
    return {"identity":old["chosen_state"],"probabilities":p,
      "glyph_parameters":{
        "stroke_scale":sum(p[s]*GLYPH_PROFILES[s][0] for s in LABELS),
        "width_scale":sum(p[s]*GLYPH_PROFILES[s][1] for s in LABELS),
        "slant_tangent":sum(p[s]*GLYPH_PROFILES[s][2] for s in LABELS)},
      "model":old["model_id"],"training_examples":12,
      "training_data":old["training_data"],"training_data_sha256":old["training_data_sha256"]}
