"""BPHS Vol. I Ch.27 — source-traceable calculation primitives.

This is deliberately a CORE calculator, not a certified full Shadbala engine.
All inputs are explicit; no missing astronomical/calendar values are guessed.
Units: longitude/declination in degrees; bala in Virupas (60 = 1 Rupa).
Source: R. Santhanam, BPHS Vol. I, Ranjan Publications (1984), Ch.27,
printed pp.263-288. See docs/BPHS_CH27_SOURCE_VERIFICATION.md.
"""
from __future__ import annotations
from typing import Mapping
import math

PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
VARGAS = ("rasi", "hora", "drekkana", "saptamsa", "navamsa", "dwadasamsa", "trimsamsa")
DEBILITATION = {"Sun": 190.0, "Moon": 213.0, "Mars": 118.0,
                "Mercury": 345.0, "Jupiter": 275.0, "Venus": 177.0,
                "Saturn": 20.0}
# Zero-strength cusp per BPHS Ch.27 vv.7-7½; full-strength cusp is opposite.
ZERO_DIG_CUSP = {"Sun": "cusp4", "Mars": "cusp4", "Jupiter": "cusp7",
                 "Mercury": "cusp7", "Venus": "cusp10", "Moon": "cusp10",
                 "Saturn": "ascendant"}
NAISARGIKA = {p: (i + 1) * 60.0 / 7.0 for p, i in
              (("Saturn",0),("Mars",1),("Mercury",2),("Jupiter",3),
               ("Venus",4),("Moon",5),("Sun",6))}
DIGNITY_VIRUPAS = {"moolatrikona":45.0,"own":30.0,"extreme_friend":20.0,
                   "friend":15.0,"neutral":10.0,"enemy":4.0,"extreme_enemy":2.0}


def _planet(p: str) -> str:
    if p not in PLANETS: raise ValueError(f"planet must be one of {PLANETS}; nodes are excluded")
    return p


def _angle(x: float, name: str="longitude") -> float:
    x=float(x)
    if not math.isfinite(x) or not 0 <= x < 360: raise ValueError(f"{name} must be finite and in [0, 360)")
    return x


def _unit_interval(x: float, name: str) -> float:
    x=float(x)
    if not math.isfinite(x) or not 0 <= x <= 1: raise ValueError(f"{name} must be in [0, 1]")
    return x


def circular_distance(a: float, b: float) -> float:
    """Shortest angular separation in [0,180]."""
    d=(_angle(a)-_angle(b)) % 360.0
    return min(d,360.0-d)


def uchcha_bala(planet: str, longitude: float) -> float:
    """(shortest distance from deep debilitation point)/3; max 60 Virupas."""
    p=_planet(planet); lon=_angle(longitude)
    return circular_distance(lon, DEBILITATION[p]) / 3.0


def saptavargaja_bala(planet: str, dignity_by_varga: Mapping[str,str]) -> dict:
    """BPHS Ch.27 vv.2-4. Dignities must be resolved upstream from BPHS tables."""
    _planet(planet)
    missing=set(VARGAS)-set(dignity_by_varga)
    extra=set(dignity_by_varga)-set(VARGAS)
    if missing or extra: raise ValueError(f"exactly seven BPHS vargas required; missing={sorted(missing)}, extra={sorted(extra)}")
    parts={}
    for v in VARGAS:
        d=dignity_by_varga[v]
        if d not in DIGNITY_VIRUPAS: raise ValueError(f"unsupported dignity for {v}: {d}")
        parts[v]=DIGNITY_VIRUPAS[d]
    return {"parts_virupas":parts,"total_virupas":sum(parts.values())}


def ojhayugma_bala(planet: str, rasi_index: int, navamsa_index: int) -> float:
    """15 Virupas each for BPHS odd/even Rasi and Navamsa parity."""
    p=_planet(planet)
    if not 0<=int(rasi_index)<=11 or not 0<=int(navamsa_index)<=11: raise ValueError("sign indices must be 0..11 (Aries=0)")
    want_even=p in ("Moon","Venus")
    def qualifies(i): return ((i+1)%2==0) if want_even else ((i+1)%2==1)
    return 15.0*int(qualifies(int(rasi_index)))+15.0*int(qualifies(int(navamsa_index)))


def kendradi_bala(house_number: int) -> float:
    h=int(house_number)
    if h not in range(1,13): raise ValueError("house_number must be 1..12")
    if h in (1,4,7,10): return 60.0
    if h in (2,5,8,11): return 30.0
    return 15.0


def drekkana_bala(planet: str, drekkana_number: int) -> float:
    p=_planet(planet); d=int(drekkana_number)
    if d not in (1,2,3): raise ValueError("drekkana_number must be 1, 2 or 3")
    expected={"Sun":1,"Mars":1,"Jupiter":1,"Moon":2,"Venus":2,"Mercury":3,"Saturn":3}[p]
    return 15.0 if d==expected else 0.0


def sthana_bala(planet: str, *, longitude: float, dignity_by_varga: Mapping[str,str],
                 rasi_index: int, navamsa_index: int, house_number: int,
                 drekkana_number: int) -> dict:
    parts={"uchcha":uchcha_bala(planet,longitude),
           "saptavargaja":saptavargaja_bala(planet,dignity_by_varga)["total_virupas"],
           "ojhayugma":ojhayugma_bala(planet,rasi_index,navamsa_index),
           "kendradi":kendradi_bala(house_number),
           "drekkana":drekkana_bala(planet,drekkana_number)}
    return {"parts_virupas":parts,"total_virupas":sum(parts.values()),"total_rupas":sum(parts.values())/60.0}


def dig_bala(planet: str, longitude: float, cusps: Mapping[str,float]) -> float:
    """BPHS directional bala from the zero-strength opposite cusp, /3."""
    p=_planet(planet); key=ZERO_DIG_CUSP[p]
    if key not in cusps: raise ValueError(f"missing required cusp: {key}")
    return circular_distance(_angle(longitude),_angle(cusps[key],key))/3.0


def nathonnatha_bala(planet: str, nata_ghatis: float) -> float:
    """Nata is apparent ghatis from sunrise/sunset midpoint; accepted range 0..30."""
    p=_planet(planet); n=float(nata_ghatis)
    if not math.isfinite(n) or not 0<=n<=30: raise ValueError("nata_ghatis must be 0..30")
    if p=="Mercury": return 60.0
    moon_group=p in ("Moon","Mars","Saturn")
    return 2.0*n if moon_group else 60.0-2.0*n


def paksha_bala(planet: str, sun_longitude: float, moon_longitude: float, *,
                mercury_malefic: bool=False) -> float:
    """BPHS Ch.27 vv.10-11; Moon's own paksha value is doubled."""
    p=_planet(planet)
    elong=(_angle(moon_longitude)-_angle(sun_longitude))%360.0
    bright=min(elong,360.0-elong)/3.0
    is_benefic=p in ("Mercury","Jupiter","Venus") and not (p=="Mercury" and mercury_malefic)
    if p=="Moon":
        # BPHS note: waxing Moon is benefic; waning/dark-half Moon is malefic;
        # Moon's resulting Paksha Bala is doubled.
        moon_value=bright if elong<=180.0 else 60.0-bright
        return 2.0*moon_value
    return bright if is_benefic else 60.0-bright


def tribhaga_bala(planet: str, *, is_day: bool, third: int) -> float:
    """Jupiter always 60; one day/night ruler receives 60 in its third."""
    p=_planet(planet); t=int(third)
    if t not in (1,2,3): raise ValueError("third must be 1, 2 or 3")
    if p=="Jupiter": return 60.0
    ruler=({1:"Mercury",2:"Sun",3:"Saturn"} if is_day else {1:"Moon",2:"Venus",3:"Mars"})[t]
    return 60.0 if p==ruler else 0.0


def varsha_masa_dina_hora_bala(planet: str, *, varsha_lord: str, masa_lord: str,
                                dina_lord: str, hora_lord: str) -> dict:
    """BPHS values 15/30/45/60. Lord calculation is intentionally upstream."""
    p=_planet(planet)
    for lord in (varsha_lord,masa_lord,dina_lord,hora_lord): _planet(lord)
    parts={"varsha":15.0 if p==varsha_lord else 0.0,
           "masa":30.0 if p==masa_lord else 0.0,
           "dina":45.0 if p==dina_lord else 0.0,
           "hora":60.0 if p==hora_lord else 0.0}
    return {"parts_virupas":parts,"total_virupas":sum(parts.values())}


def ayana_bala(planet: str, declination_degrees: float) -> float:
    """BPHS Ch.27 vv.15-17 simple formula; source's sign convention retained."""
    p=_planet(planet); dec=float(declination_degrees)
    if not math.isfinite(dec) or not -23.5<=dec<=23.5: raise ValueError("declination_degrees outside plausible solar-obliquity range")
    # Plus for Moon/Saturn south; Sun/Mars/Jupiter/Venus north; Mercury always plus.
    if p=="Mercury": signed=23.45+abs(dec)
    elif p in ("Moon","Saturn"): signed=23.45-dec
    else: signed=23.45+dec
    value=signed*(60.0/46.9)
    if p=="Sun": value*=2.0
    return max(0.0,value)


def cheshta_bala(planet: str, *, ayana_virupas: float|None=None,
                 paksha_virupas: float|None=None, mean_longitude: float|None=None,
                 true_longitude: float|None=None, seeghrocca_longitude: float|None=None) -> float:
    """BPHS vv.18,24-25. Sun=Ayana, Moon=Paksha, Mars-Saturn kendra/3."""
    p=_planet(planet)
    if p=="Sun":
        if ayana_virupas is None: raise ValueError("Sun Cheshta requires BPHS Ayana Bala")
        return float(ayana_virupas)
    if p=="Moon":
        if paksha_virupas is None: raise ValueError("Moon Cheshta requires BPHS Paksha Bala")
        return float(paksha_virupas)
    if None in (mean_longitude,true_longitude,seeghrocca_longitude): raise ValueError("Mars-Saturn Cheshta requires mean, true and Seeghrocca longitudes")
    mean=_angle(mean_longitude,"mean_longitude"); true=_angle(true_longitude,"true_longitude"); apogee=_angle(seeghrocca_longitude,"seeghrocca_longitude")
    average=((mean+true)/2.0)%360.0
    return circular_distance(apogee,average)/3.0


def drik_bala(*, benefic_drishti_pinda: float, malefic_drishti_pinda: float,
              mercury_jupiter_full_aspect_virupas: float=0.0) -> float:
    """BPHS Ch.27 v.19; inputs must be source-derived quantitative Drishti Pinda."""
    b=float(benefic_drishti_pinda); m=float(malefic_drishti_pinda); full=float(mercury_jupiter_full_aspect_virupas)
    if any(not math.isfinite(x) or x<0 for x in (b,m,full)): raise ValueError("Drishti inputs must be finite non-negative Virupas")
    return b/4.0-m/4.0+full


def minimum_strength_status(planet: str, total_virupas: float) -> dict:
    thresholds={"Sun":390.0,"Moon":360.0,"Mars":300.0,"Mercury":420.0,
                "Jupiter":390.0,"Venus":330.0,"Saturn":300.0}
    p=_planet(planet); v=float(total_virupas)
    return {"required_virupas":thresholds[p],"actual_virupas":v,
            "meets_minimum":v>=thresholds[p]}


def calculate_bphs_core(chart: Mapping) -> dict:
    """Calculate explicit source-derived subcomponents; fail closed on missing inputs.

    Not a final six-bala total: Kala/Ayana/Cheshta/Yuddha display conventions and
    quantitative Drik inputs still need a locked source profile and reference test.
    """
    required=("planets","sun_longitude","moon_longitude","nata_ghatis","is_day","third",
              "varsha_lord","masa_lord","dina_lord","hora_lord")
    missing=[k for k in required if k not in chart]
    if missing: raise ValueError("missing chart inputs: "+", ".join(missing))
    if set(chart["planets"])!=set(PLANETS): raise ValueError("planets must contain exactly Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn")
    out={}
    for p in PLANETS:
        d=chart["planets"][p]
        req=("longitude","dignity_by_varga","rasi_index","navamsa_index","house_number","drekkana_number","cusps","declination_degrees")
        miss=[k for k in req if k not in d]
        if miss: raise ValueError(f"{p} missing inputs: {', '.join(miss)}")
        sth=sthana_bala(p,longitude=d["longitude"],dignity_by_varga=d["dignity_by_varga"],rasi_index=d["rasi_index"],navamsa_index=d["navamsa_index"],house_number=d["house_number"],drekkana_number=d["drekkana_number"])
        dig=dig_bala(p,d["longitude"],d["cusps"])
        pak=paksha_bala(p,chart["sun_longitude"],chart["moon_longitude"],mercury_malefic=bool(d.get("mercury_malefic",False)))
        ay=ayana_bala(p,d["declination_degrees"])
        cheshta=cheshta_bala(p,ayana_virupas=ay,paksha_virupas=pak,mean_longitude=d.get("mean_longitude"),true_longitude=d.get("true_longitude"),seeghrocca_longitude=d.get("seeghrocca_longitude"))
        vmdh=varsha_masa_dina_hora_bala(p,varsha_lord=chart["varsha_lord"],masa_lord=chart["masa_lord"],dina_lord=chart["dina_lord"],hora_lord=chart["hora_lord"])
        kala_known={"nathonnatha":nathonnatha_bala(p,chart["nata_ghatis"]),"paksha":pak,"tribhaga":tribhaga_bala(p,is_day=bool(chart["is_day"]),third=chart["third"]),**vmdh["parts_virupas"],"ayana":ay}
        out[p]={"sthana_bala":sth,"dig_bala_virupas":dig,"kala_subcomponents_virupas":kala_known,
                "cheshta_bala_virupas":cheshta,"naisargika_bala_virupas":NAISARGIKA[p],
                "drik_bala":"not_calculated_missing_verified_quantitative_drishti_pinda",
                "total_shadbala":"not_calculated_source_convention_and_drik_validation_pending"}
    return {"system":"BPHS_Vol_I_Ch27_R_Santhanam_1984","status":"CORE_SUBCOMPONENTS_ONLY_NOT_ACCEPTED_ENGINE",
            "units":"Virupas; 60 Virupas = 1 Rupa","planets":out,
            "warnings":["Drik Bala requires validated quantitative BPHS Chapter 26 Drishti Pinda.",
                        "Kala/Ayana/Cheshta display convention must be frozen to avoid double counting.",
                        "Yuddha strength transfer is not applied without independently resolved victor and validated pre-war totals.",
                        "Calendar lord calculation is supplied explicitly; this module does not infer BPHS Ahargana/planetary-hour convention."]}
