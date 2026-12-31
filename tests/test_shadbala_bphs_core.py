import math
import pytest
from shadbala_bphs import *


def test_uchcha_examples_and_bounds():
    assert uchcha_bala("Sun",190)==0
    assert uchcha_bala("Sun",10)==60
    assert 0 <= uchcha_bala("Mars",108) <= 60


def test_saptavargaja_all_weights():
    d={v:k for v,k in zip(VARGAS,["moolatrikona","own","extreme_friend","friend","neutral","enemy","extreme_enemy"])}
    r=saptavargaja_bala("Sun",d)
    assert r["total_virupas"]==126


def test_saptavargaja_rejects_missing_varga():
    with pytest.raises(ValueError): saptavargaja_bala("Sun",{"rasi":"own"})


def test_ojhayugma_parity():
    assert ojhayugma_bala("Sun",0,2)==30
    assert ojhayugma_bala("Venus",1,3)==30
    assert ojhayugma_bala("Sun",1,2)==15


def test_kendradi_groups():
    assert [kendradi_bala(x) for x in (1,2,3,4)]==[60,30,15,60]


def test_drekkana_gender_classes():
    assert drekkana_bala("Sun",1)==15
    assert drekkana_bala("Moon",2)==15
    assert drekkana_bala("Saturn",3)==15
    assert drekkana_bala("Mercury",1)==0


def test_dig_bala_zero_and_max():
    assert dig_bala("Sun",180,{"cusp4":180})==0
    assert dig_bala("Sun",0,{"cusp4":180})==60


def test_nathonnatha_groups():
    assert nathonnatha_bala("Moon",15)==30
    assert nathonnatha_bala("Sun",15)==30
    assert nathonnatha_bala("Mercury",0)==60


def test_paksha_bala_new_and_full_moon():
    assert paksha_bala("Jupiter",0,0)==0
    assert paksha_bala("Jupiter",0,180)==60
    assert paksha_bala("Saturn",0,180)==0
    assert paksha_bala("Moon",0,180)==120
    assert paksha_bala("Moon",0,270)==60


def test_mercury_malefic_flag():
    assert paksha_bala("Mercury",0,180)==60
    assert paksha_bala("Mercury",0,180,mercury_malefic=True)==0


def test_tribhaga_rules():
    assert tribhaga_bala("Jupiter",is_day=False,third=2)==60
    assert tribhaga_bala("Mercury",is_day=True,third=1)==60
    assert tribhaga_bala("Moon",is_day=True,third=1)==0


def test_varsha_masa_dina_hora_points():
    r=varsha_masa_dina_hora_bala("Jupiter",varsha_lord="Jupiter",masa_lord="Venus",dina_lord="Mars",hora_lord="Sun")
    assert r["total_virupas"]==15


def test_ayana_planet_signs():
    assert ayana_bala("Mercury",0)==pytest.approx(30)
    assert ayana_bala("Sun",0)==pytest.approx(60)
    assert ayana_bala("Sun",23.45)==pytest.approx(120)
    assert ayana_bala("Saturn",-10)>ayana_bala("Saturn",10)


def test_cheshta_sun_moon_and_outer_planets():
    assert cheshta_bala("Sun",ayana_virupas=42)==42
    assert cheshta_bala("Moon",paksha_virupas=35)==35
    assert cheshta_bala("Mars",mean_longitude=0,true_longitude=0,seeghrocca_longitude=180)==60


def test_drik_quarter_adjustments():
    assert drik_bala(benefic_drishti_pinda=40,malefic_drishti_pinda=20,mercury_jupiter_full_aspect_virupas=5)==10


def test_nodes_rejected():
    with pytest.raises(ValueError): uchcha_bala("Rahu",100)


def test_minimum_thresholds():
    assert minimum_strength_status("Mercury",420)["meets_minimum"] is True
    assert minimum_strength_status("Mercury",419.99)["meets_minimum"] is False


def test_bad_longitude_rejected():
    with pytest.raises(ValueError): uchcha_bala("Sun",360)


def _minimal_complete_core_input():
    planets={}
    for p in PLANETS:
        planets[p]={
            "longitude":float(DEBILITATION[p]),
            "dignity_by_varga":{v:"own" for v in VARGAS},
            "rasi_index":0,"navamsa_index":0,"house_number":1,
            "drekkana_number":1 if p in ("Sun","Mars","Jupiter") else (2 if p in ("Moon","Venus") else 3),
            "cusps":{"cusp4":180.0,"cusp7":180.0,"cusp10":180.0,"ascendant":180.0},
            "declination_degrees":0.0,
            "mean_longitude":0.0,"true_longitude":0.0,"seeghrocca_longitude":180.0,
        }
    return {"planets":planets,"sun_longitude":0.0,"moon_longitude":90.0,
            "nata_ghatis":15.0,"is_day":True,"third":1,
            "varsha_lord":"Jupiter","masa_lord":"Venus","dina_lord":"Mars","hora_lord":"Sun"}


def test_core_calculator_returns_subcomponents_not_fake_total():
    r=calculate_bphs_core(_minimal_complete_core_input())
    assert r["status"]=="CORE_SUBCOMPONENTS_ONLY_NOT_ACCEPTED_ENGINE"
    assert set(r["planets"])==set(PLANETS)
    assert r["planets"]["Sun"]["total_shadbala"].startswith("not_calculated")
    assert r["planets"]["Sun"]["drik_bala"].startswith("not_calculated")


def test_core_sun_moon_cheshta_identity_does_not_create_total():
    result = calculate_bphs_core(_minimal_complete_core_input())

    sun = result["planets"]["Sun"]
    moon = result["planets"]["Moon"]

    # BPHS 27.18 identity: Sun Cheshta equals Ayana;
    # Moon Cheshta equals her Paksha Bala.
    assert sun["cheshta_bala_virupas"] == pytest.approx(
        sun["kala_subcomponents_virupas"]["ayana"]
    )
    assert moon["cheshta_bala_virupas"] == pytest.approx(
        moon["kala_subcomponents_virupas"]["paksha"]
    )

    # These are separate display fields, not permission to sum
    # the same underlying strength twice.
    assert sun["total_shadbala"].startswith("not_calculated")
    assert moon["total_shadbala"].startswith("not_calculated")


def test_core_calculator_rejects_missing_planet_fields():
    c=_minimal_complete_core_input()
    del c["planets"]["Saturn"]["cusps"]
    with pytest.raises(ValueError,match="Saturn missing inputs"):
        calculate_bphs_core(c)

def test_saptavargaja_each_dignity_has_exact_bphs_weight():
    expected_weights = {
        "moolatrikona": 45,
        "own": 30,
        "extreme_friend": 20,
        "friend": 15,
        "neutral": 10,
        "enemy": 4,
        "extreme_enemy": 2,
    }

    for dignity, expected_weight in expected_weights.items():
        result = saptavargaja_bala(
            "Sun",
            {varga: dignity for varga in VARGAS},
        )

        assert result["parts_virupas"] == {
            varga: expected_weight for varga in VARGAS
        }
        assert result["total_virupas"] == expected_weight * 7
