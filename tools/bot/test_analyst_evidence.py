import json
import unittest

import analyst_evidence as evidence
import benchmark_local_pair as pair


class EvidenceTests(unittest.TestCase):
    def test_computes_aggregate_leader_and_indices_without_case_expected(self):
        run = {"hero": "hobo", "result": "win", "killer": "", "dealt": {"mosin": 9999},
               "waves": [{"w": 3, "dmg": 5.25, "src": {"?": 100, "chaser": 5}},
                         {"w": 6, "dmg": 7.5, "src": {"chaser": 3, "squid_gopnik": 7}}]}
        facts = evidence.facts_for(run)
        self.assertEqual(facts["metrics"]["total_received"], 12.75)
        self.assertEqual(facts["metrics"]["dominant_source"], "chaser")
        self.assertIsNone(facts["metrics"]["killer"])
        self.assertEqual(facts["wave_paths"]["6"], "waves[1]")
        self.assertEqual(facts["largest_outgoing"], "mosin")

    def test_missing_damage_stays_null_even_when_sources_exist(self):
        facts = evidence.facts_for({"waves": [{"w": 2, "src": {"chaser": 3}}]})
        self.assertIsNone(facts["metrics"]["total_received"])

    def test_literal_reader_handles_comments_braces_strings_and_constants(self):
        text = 'const AMOUNT: float = 2.5\nvar ITEMS: Dictionary = {\n# } fake close\n&"x": {"tag":"}", "fx": {&"dash": AMOUNT}, "flag": true}}\n'
        parsed = evidence.literal_table(text, "ITEMS")
        self.assertEqual(parsed["x"]["fx"]["dash"], 2.5)
        self.assertEqual(parsed["x"]["tag"], "}")
        self.assertIs(parsed["x"]["flag"], True)
        with self.assertRaises((ValueError, SyntaxError)):
            evidence.literal_table('var ITEMS: Dictionary = {"x": forbidden()}', "ITEMS")

    def test_glossary_uses_real_modifiers_and_keeps_item_weapon_namespaces(self):
        run = {"hero": "dacha", "weapons": [{"id": "stink_lamp"}, {"id": "slipper"}]}
        glossary = evidence.glossary_for(run, {"text": "rubber_boot chef_apron cursed_mirror"})
        entries = glossary["entries"]
        self.assertEqual(entries["rubber_boot"]["item"]["mods"], {"speed": 8.0, "dodge": -2.0})
        self.assertEqual(entries["cursed_mirror"]["item"]["mods"]["dodge"], -15.0)
        self.assertNotIn("armor", entries["chef_apron"]["item"]["mods"])
        self.assertIn("item", entries["stink_lamp"])
        self.assertIn("weapon", entries["stink_lamp"])
        self.assertAlmostEqual(entries["slipper"]["weapon"]["damage"], 27 * .9747)
        self.assertEqual(glossary["hero_ult_kind"], "heal")

    def test_supported_prompt_gets_evidence_without_human_reviews(self):
        messages = pair.critic_messages({"input": {"result": "win"}, "expected": {"secret": True}}, {},
                                        evidence={"calculated_facts": {"metrics": {"result": "win"}}})
        payload = json.loads(messages[1]["content"])
        self.assertEqual(payload["evidence"]["calculated_facts"]["metrics"]["result"], "win")
        self.assertNotIn("secret", str(messages))


if __name__ == "__main__":
    unittest.main()
