import unittest

from life_area_analysis import build_life_area_analysis


class LifeAreaAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.bhava = {
            "available": True,
            "houses": [
                {
                    "house": number,
                    "sign": "मेष",
                    "lord": "Mars",
                    "lord_np": "मंगल",
                    "lord_state": {"available": True},
                    "is_empty": number != 1,
                    "occupants": ["Sun"] if number == 1 else [],
                    "aspects": [],
                    "conjunctions": [],
                }
                for number in range(1, 13)
            ],
        }

    def test_returns_all_twelve_life_areas(self):
        result = build_life_area_analysis(self.bhava)
        self.assertTrue(result["available"])
        self.assertEqual(len(result["areas"]), 12)

    def test_each_area_contains_its_house_evidence(self):
        result = build_life_area_analysis(self.bhava)
        for area in result["areas"]:
            with self.subTest(area=area["key"]):
                self.assertTrue(area["available"])
                self.assertEqual(area["evidence"][0]["house"], area["houses"][0])

    def test_preserves_existing_house_facts(self):
        result = build_life_area_analysis(self.bhava)
        first = result["areas"][0]["evidence"][0]
        self.assertEqual(first["occupants"], ["Sun"])
        self.assertEqual(first["lord"], "Mars")

    def test_missing_house_is_disclosed(self):
        partial = {"houses": self.bhava["houses"][:-1]}
        result = build_life_area_analysis(partial)
        last_area = result["areas"][-1]
        self.assertFalse(last_area["available"])
        self.assertEqual(last_area["evidence"], [])
        self.assertEqual(last_area["rule_status"], "insufficient_evidence")

    def test_invalid_input_returns_unavailable(self):
        result = build_life_area_analysis(None)
        self.assertFalse(result["available"])
        self.assertEqual(result["areas"], [])

    def test_does_not_mutate_source(self):
        before = repr(self.bhava)
        build_life_area_analysis(self.bhava)
        self.assertEqual(repr(self.bhava), before)

    def test_no_unverified_rules_are_applied(self):
        result = build_life_area_analysis(self.bhava)
        self.assertEqual(
            result["rule_status"],
            "evidence_only_no_unverified_interpretation",
        )
        for area in result["areas"]:
            self.assertEqual(area["rule_status"], "no_verified_rule_applied")
            self.assertEqual(area["applied_rules"], [])

    def test_planet_and_aspect_are_reported_as_facts_not_fruit(self):
        chart = {"houses": [dict(self.bhava["houses"][0])]}
        house = chart["houses"][0]
        house["lord_state"] = {
            "available": True,
            "planet": "Mars",
            "house": 6,
            "sign": "मीन",
            "dignity": "नीच",
        }
        house["occupants"] = [{"planet": "Venus", "sign": "मेष"}]
        house["aspects"] = [{"planet": "Jupiter", "aspect_number": 7}]
        house["conjunctions"] = [{"planet_a": "Sun", "planet_b": "Venus"}]

        area = build_life_area_analysis(chart)["areas"][0]

        self.assertIn("मंगल", area["lord_analysis"]["text"])
        self.assertIn("शुक्र", area["occupant_analysis"][0]["interpretation"])
        self.assertIn("बृहस्पति", area["aspect_analysis"][0]["interpretation"])
        self.assertIn("सूर्य", area["conjunction_analysis"][0]["interpretation"])
        self.assertEqual(area["applied_rules"], [])
        self.assertIn("फलादेश", area["synthesis"])

    def test_all_areas_have_distinct_titles_and_house_numbers(self):
        result = build_life_area_analysis(self.bhava)
        self.assertEqual(len({a["title"] for a in result["areas"]}), 12)
        self.assertEqual(
            [a["houses"][0] for a in result["areas"]],
            list(range(1, 13)),
        )


    def test_preserves_degree_in_sign_for_lord_and_occupants(self):
        chart = {"houses": [dict(self.bhava["houses"][0])]}
        house = chart["houses"][0]
        house["lord_state"] = {
            "available": True,
            "planet": "Mars",
            "house": 6,
            "sign": "मीन",
            "degree_in_sign": 12.345,
        }
        house["occupants"] = [{
            "planet": "Venus",
            "sign": "मेष",
            "house": 1,
            "degree_in_sign": 23.456,
        }]

        area = build_life_area_analysis(chart)["areas"][0]

        self.assertEqual(
            area["lord_analysis"]["facts"]["degree_in_sign"], 12.345
        )
        self.assertEqual(
            area["occupant_analysis"][0]["facts"]["degree_in_sign"], 23.456
        )


if __name__ == "__main__":
    unittest.main()


class LifeAreaPlanetEvidenceTests(unittest.TestCase):
    def test_d1_evidence_includes_lord_and_string_occupants(self):
        bhava = {
            "houses": [{
                "house": 1,
                "lord": "Mars",
                "lord_state": {
                    "available": True,
                    "planet": "Mars",
                    "sign": "मीन",
                    "sign_index": 11,
                    "degree_in_sign": 12.5,
                    "house": 6,
                },
                "occupants": ["Sun"],
                "aspects": [],
                "conjunctions": [],
            }]
        }

        result = build_life_area_analysis(bhava)
        area = result["areas"][0]
        facts = area["d1_planet_evidence"]

        self.assertEqual(
            [item["planet"] for item in facts],
            ["Mars", "Sun"],
        )
        self.assertEqual(facts[0]["roles"], ["house_lord"])
        self.assertEqual(facts[0]["facts"]["degree_in_sign"], 12.5)
        self.assertEqual(facts[1]["roles"], ["occupant"])
        self.assertFalse(facts[1]["available"])
        self.assertEqual(area["applied_rules"], [])

    def test_d1_lord_also_occupant_is_not_duplicated(self):
        bhava = {
            "houses": [{
                "house": 1,
                "lord": "Mars",
                "lord_state": {
                    "available": True,
                    "planet": "Mars",
                    "sign": "मेष",
                    "house": 1,
                },
                "occupants": [{"planet": "Mars", "sign": "मेष"}],
                "aspects": [],
                "conjunctions": [],
            }]
        }

        area = build_life_area_analysis(bhava)["areas"][0]
        facts = area["d1_planet_evidence"]

        self.assertEqual(len(facts), 1)
        self.assertEqual(
            facts[0]["roles"],
            ["house_lord", "occupant"],
        )

    def test_d9_receives_d1_lord_and_string_occupant(self):
        bhava = {
            "houses": [{
                "house": 1,
                "lord": "Mars",
                "lord_state": {"available": True, "planet": "Mars"},
                "occupants": ["Sun"],
                "aspects": [],
                "conjunctions": [],
            }]
        }
        vargas = {
            "D9": {
                "available": True,
                "ascendant_sign": "मेष",
                "planet_analysis": [
                    {"planet": "Mars", "sign": "मकर", "house": 10},
                    {"planet": "Sun", "sign": "सिंह", "house": 5},
                ],
            }
        }

        area = build_life_area_analysis(bhava, vargas)["areas"][0]
        d9_names = [
            item["planet"] for item in area["d9_evidence"]["planets"]
        ]

        self.assertEqual(d9_names, ["Mars", "Sun"])
        self.assertEqual(
            area["d9_evidence"]["status"],
            "factual_comparison_only",
        )
        self.assertIsNone(area["d9_evidence"]["interpretation"])
        self.assertEqual(area["applied_rules"], [])


class LifeAreaRelationshipEvidenceTests(unittest.TestCase):
    def test_d1_evidence_includes_aspect_source_and_conjunction_members(self):
        bhava = {
            "houses": [{
                "house": 1,
                "lord": "Mars",
                "lord_state": {
                    "available": True,
                    "planet": "Mars",
                    "sign": "मेष",
                    "house": 1,
                },
                "occupants": [{"planet": "Venus", "sign": "मेष", "house": 1}],
                "aspects": [{
                    "planet": "Jupiter",
                    "aspect_number": 5,
                    "source_sign": "धनु",
                    "source_house": 9,
                    "source_dignity": "स्वगृही",
                }],
                "conjunctions": [{
                    "planet_a": "Venus",
                    "planet_b": "Mercury",
                    "orb": 3.2,
                }],
            }]
        }

        area = build_life_area_analysis(bhava)["areas"][0]
        records = {
            item["planet"]: item
            for item in area["d1_planet_evidence"]
        }

        self.assertEqual(
            records["Jupiter"]["roles"],
            ["aspect_source"],
        )
        self.assertEqual(
            records["Jupiter"]["facts"]["aspect_number"],
            5,
        )
        self.assertEqual(
            records["Jupiter"]["facts"]["source_house"],
            9,
        )
        self.assertIn("conjunction_member", records["Venus"]["roles"])
        self.assertIn("conjunction_member", records["Mercury"]["roles"])
        self.assertTrue(records["Mercury"]["available"])
        self.assertTrue(records["Venus"]["available"])
        self.assertEqual(
            records["Venus"]["relations"][0]["other_planet"],
            "Mercury",
        )
        self.assertEqual(
            records["Mercury"]["relations"][0]["other_planet"],
            "Venus",
        )
        self.assertEqual(area["applied_rules"], [])
        self.assertEqual(area["rule_status"], "no_verified_rule_applied")

class LifeAreaLordPlacementTests(unittest.TestCase):
    def test_lord_placement_links_source_house_to_destination_area(self):
        bhava = {
            "houses": [{
                "house": 1,
                "sign": "मेष",
                "lord": "Mars",
                "lord_state": {
                    "available": True,
                    "planet": "Mars",
                    "house": 10,
                    "sign": "मकर",
                },
                "occupants": [],
                "aspects": [],
                "conjunctions": [],
            }, {
                "house": 10,
                "sign": "मकर",
                "lord": "Saturn",
                "lord_state": {
                    "available": True,
                    "planet": "Saturn",
                    "house": 4,
                    "sign": "कर्कट",
                },
                "occupants": [],
                "aspects": [],
                "conjunctions": [],
            }],
        }

        result = build_life_area_analysis(bhava)
        areas = {item["key"]: item for item in result["areas"]}

        placement = areas["personality"]["lord_placement"]
        self.assertTrue(placement["available"])
        self.assertEqual(placement["from_house"], 1)
        self.assertEqual(placement["to_house"], 10)
        self.assertEqual(placement["to_life_area_key"], "career")
        self.assertEqual(placement["to_house_lord"], "Saturn")
        self.assertIsNone(placement["interpretation"])
        self.assertEqual(
            areas["personality"]["applied_rules"], []
        )

    def test_missing_lord_placement_is_not_inferred(self):
        bhava = {
            "houses": [{
                "house": 1,
                "lord": "Mars",
                "lord_state": {
                    "available": True,
                    "planet": "Mars",
                },
                "occupants": [],
                "aspects": [],
                "conjunctions": [],
            }],
        }

        result = build_life_area_analysis(bhava)
        personality = result["areas"][0]
        self.assertFalse(personality["lord_placement"]["available"])
        self.assertEqual(
            personality["lord_placement"]["status"],
            "lord_placement_unavailable",
        )


class LifeAreaD1LordEvidenceTests(unittest.TestCase):
    def _bhava(self):
        return {
            "houses": [{
                "house": 1,
                "sign": "मेष",
                "lord": "Mars",
                "lord_state": {
                    "available": True,
                    "planet": "Mars",
                    "sign": "मकर",
                    "sign_index": 9,
                    "degree_in_sign": 12.5,
                    "house": 10,
                    "dignity": "उच्च",
                    "retrograde": False,
                    "combust": False,
                    "nakshatra": "श्रवण",
                    "pada": 1,
                },
                "occupants": [],
                "aspects": [],
                "conjunctions": [],
            }]
        }

    def _varga(self):
        return {
            "D1": {
                "available": True,
                "planet_analysis": [{
                    "planet": "Mars",
                    "planet_np": "मंगल",
                    "sign": "मकर",
                    "sign_index": 9,
                    "house": 10,
                    "dignity": {"status": "exalted"},
                    "owned_houses": [1, 8],
                    "aspects_given": [{"aspect_number": 4, "target_house": 1}],
                    "aspects_received": [{"planet": "Jupiter", "aspect_number": 5}],
                    "conjunctions": ["Saturn"],
                    "relationships": {
                        "natural": "neutral",
                        "temporary": "friend",
                        "compound": "friend",
                    },
                    "dispositor": {
                        "available": True,
                        "planet": "Saturn",
                        "sign": "मकर",
                    },
                }],
            }
        }

    def test_lord_receives_complete_existing_d1_chart_evidence(self):
        result = build_life_area_analysis(self._bhava(), self._varga())
        area = result["areas"][0]

        original = area["lord_analysis"]["facts"]
        evidence = area["lord_analysis"]["d1_chart_evidence"]

        self.assertTrue(evidence["available"])
        self.assertEqual(evidence["status"], "factual_chart_analysis_only")
        self.assertEqual(evidence["facts"]["owned_houses"], [1, 8])
        self.assertEqual(
            evidence["facts"]["aspects_received"][0]["planet"], "Jupiter"
        )
        self.assertEqual(evidence["facts"]["aspects_given"][0]["aspect_number"], 4)
        self.assertEqual(evidence["facts"]["conjunctions"], ["Saturn"])
        self.assertEqual(evidence["facts"]["relationships"]["compound"], "friend")
        self.assertEqual(evidence["facts"]["dispositor"]["planet"], "Saturn")

        self.assertEqual(original["degree_in_sign"], 12.5)
        self.assertEqual(original["nakshatra"], "श्रवण")
        self.assertEqual(original["pada"], 1)
        self.assertFalse(original["retrograde"])
        self.assertFalse(original["combust"])
        self.assertEqual(area["applied_rules"], [])

    def test_missing_d1_chart_evidence_is_explicit(self):
        result = build_life_area_analysis(self._bhava())
        area = result["areas"][0]
        evidence = area["lord_analysis"]["d1_chart_evidence"]

        self.assertFalse(evidence["available"])
        self.assertEqual(evidence["division"], "D1")
        self.assertEqual(evidence["status"], "d1_chart_evidence_unavailable")
        self.assertEqual(evidence["facts"], {})
        self.assertEqual(area["applied_rules"], [])

    def test_duplicate_d1_planet_records_are_not_silently_selected(self):
        varga = self._varga()
        varga["D1"]["planet_analysis"].append(
            dict(varga["D1"]["planet_analysis"][0])
        )

        result = build_life_area_analysis(self._bhava(), varga)
        evidence = result["areas"][0]["lord_analysis"]["d1_chart_evidence"]

        self.assertFalse(evidence["available"])
        self.assertEqual(evidence["status"], "duplicate_d1_planet_records")
        self.assertEqual(result["areas"][0]["applied_rules"], [])


class LifeAreaD1D9ConsistencyTests(unittest.TestCase):
    def _bhava(self, sign="मकर", house=10, planet="Mars"):
        return {
            "houses": [{
                "house": 1,
                "sign": "मेष",
                "lord": "Mars",
                "lord_state": {
                    "available": True,
                    "planet": planet,
                    "sign": sign,
                    "house": house,
                },
                "occupants": [],
                "aspects": [],
                "conjunctions": [],
            }]
        }

    def _vargas(self, d1_sign="मकर", d1_house=10, d9_planets=None):
        return {
            "D1": {
                "available": True,
                "planet_analysis": [{
                    "planet": "Mars",
                    "sign": d1_sign,
                    "house": d1_house,
                }],
            },
            "D9": {
                "available": True,
                "planet_analysis": (
                    d9_planets if d9_planets is not None else [
                        {"planet": "Mars", "sign": "कर्क", "house": 4}
                    ]
                ),
            },
        }

    def test_matching_d1_sources_are_consistent(self):
        result = build_life_area_analysis(
            self._bhava(), self._vargas()
        )
        evidence = result["areas"][0]["lord_analysis"]["d1_chart_evidence"]

        self.assertEqual(evidence["consistency"]["status"], "consistent")
        self.assertEqual(
            [x["status"] for x in evidence["consistency"]["checks"]],
            ["match", "match", "match"],
        )
        self.assertEqual(result["areas"][0]["applied_rules"], [])

    def test_d1_sign_mismatch_is_reported_with_both_sources(self):
        result = build_life_area_analysis(
            self._bhava(), self._vargas(d1_sign="कुम्भ")
        )
        evidence = result["areas"][0]["lord_analysis"]["d1_chart_evidence"]

        self.assertEqual(evidence["consistency"]["status"], "mismatch")
        mismatch = evidence["consistency"]["mismatches"][0]
        self.assertEqual(mismatch["field"], "sign")
        self.assertEqual(mismatch["lord_state"], "मकर")
        self.assertEqual(mismatch["d1_planet_analysis"], "कुम्भ")
        self.assertEqual(result["areas"][0]["applied_rules"], [])

    def test_missing_d1_comparison_fact_is_unavailable(self):
        bhava = self._bhava()
        bhava["houses"][0]["lord_state"].pop("house")

        result = build_life_area_analysis(bhava, self._vargas())
        evidence = result["areas"][0]["lord_analysis"]["d1_chart_evidence"]

        self.assertEqual(evidence["consistency"]["status"], "unavailable")

    def test_d1_planet_identity_mismatch_is_reported(self):
        result = build_life_area_analysis(
            self._bhava(planet="Venus"), self._vargas()
        )
        evidence = result["areas"][0]["lord_analysis"]["d1_chart_evidence"]

        self.assertEqual(evidence["consistency"]["status"], "mismatch")
        self.assertEqual(
            evidence["consistency"]["mismatches"][0]["field"], "planet"
        )

    def test_d9_duplicate_planet_records_are_not_selected(self):
        duplicate = [
            {"planet": "Mars", "sign": "कर्क", "house": 4},
            {"planet": "Mars", "sign": "मेष", "house": 1},
        ]
        result = build_life_area_analysis(
            self._bhava(), self._vargas(d9_planets=duplicate)
        )
        item = result["areas"][0]["d9_evidence"]["planets"][0]

        self.assertFalse(item["available"])
        self.assertEqual(item["status"], "duplicate_records")
        self.assertNotIn("facts", item)
        self.assertEqual(result["areas"][0]["applied_rules"], [])

    def test_d9_missing_planet_is_explicit(self):
        result = build_life_area_analysis(
            self._bhava(), self._vargas(d9_planets=[])
        )
        item = result["areas"][0]["d9_evidence"]["planets"][0]

        self.assertFalse(item["available"])
        self.assertEqual(item["status"], "unavailable")

    def test_d9_identity_match_does_not_require_same_sign_or_house(self):
        result = build_life_area_analysis(
            self._bhava(), self._vargas()
        )
        item = result["areas"][0]["d9_evidence"]["planets"][0]

        self.assertTrue(item["available"])
        self.assertEqual(item["status"], "identity_match")
        self.assertEqual(item["facts"]["sign"], "कर्क")
        self.assertEqual(item["facts"]["house"], 4)
        self.assertEqual(result["areas"][0]["applied_rules"], [])


from app import build_vargas
from divisional_analysis import build_varga_analysis


class RealVargaLifeAreaIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.positions = {
            "Sun": {"longitude": 10.0},
            "Moon": {"longitude": 45.0},
            "Mars": {"longitude": 75.0},
            "Mercury": {"longitude": 100.0},
            "Jupiter": {"longitude": 130.0},
            "Venus": {"longitude": 160.0},
            "Saturn": {"longitude": 190.0},
            "Rahu": {"longitude": 220.0},
            "Ketu": {"longitude": 40.0},
        }

        self.vargas = build_vargas(
            self.positions,
            ascendant_longitude=75.0,
        )
        self.varga_analysis = build_varga_analysis(self.vargas)

    def test_real_varga_builder_provides_d1_and_d9_planet_evidence(self):
        for division in ("D1", "D9"):
            with self.subTest(division=division):
                chart = self.varga_analysis[division]
                self.assertTrue(chart["available"])
                self.assertIsInstance(chart["planet_analysis"], list)

                mars = [
                    item for item in chart["planet_analysis"]
                    if item["planet"] == "Mars"
                ]
                self.assertEqual(len(mars), 1)

    def test_real_varga_output_is_consumed_by_life_area_analysis(self):
        d1_mars = next(
            item
            for item in self.varga_analysis["D1"]["planet_analysis"]
            if item["planet"] == "Mars"
        )

        bhava = {
            "houses": [{
                "house": 1,
                "sign": d1_mars["sign"],
                "lord": "Mars",
                "lord_state": {
                    "available": True,
                    "planet": "Mars",
                    "sign": d1_mars["sign"],
                    "house": d1_mars["house"],
                },
                "occupants": [],
                "aspects": [],
                "conjunctions": [],
            }]
        }

        result = build_life_area_analysis(
            bhava,
            self.varga_analysis,
        )

        area = result["areas"][0]
        d1_evidence = area["lord_analysis"]["d1_chart_evidence"]
        d9_evidence = area["d9_evidence"]

        self.assertEqual(
            d1_evidence["consistency"]["status"],
            "consistent",
        )
        self.assertTrue(d9_evidence["available"])

        mars_d9 = [
            item for item in d9_evidence["planets"]
            if item["planet"] == "Mars"
        ]
        self.assertEqual(len(mars_d9), 1)
        self.assertTrue(mars_d9[0]["available"])
        self.assertEqual(mars_d9[0]["status"], "identity_match")

        self.assertEqual(area["applied_rules"], [])
