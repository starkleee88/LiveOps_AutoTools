import csv
import os
import tempfile
import unittest

from epic_tool import (
    RewardRow,
    build_config_from_gui,
    make_bingo_stamp_rows,
    make_output_rows,
    make_task_info_rows,
    make_task_notes,
)


class EpicToolTests(unittest.TestCase):
    def test_bingo_stamps_use_updated_token_quantities(self):
        rows = make_bingo_stamp_rows("1025", "11114052", "11114053", "19120201")

        self.assertEqual([row[4] for row in rows], ["8", "2", "8", "3", "8", "3", "8", "2", "8"])
        self.assertTrue(all(row[5] == "19120201" for row in rows))

    def test_mission_notes_match_new_bingo_design(self):
        notes = make_task_notes("Batwoman", False, "Gotham Bat Emblem", "Crimson Bat Emblem")

        self.assertEqual(len(notes), 20)
        self.assertEqual(notes[0], "Bingo - Batwoman - D - Spend 8 Gotham Bat Emblems")
        self.assertEqual(notes[1], "Bingo - Batwoman - D - Clear Elseworld 1 time")
        self.assertEqual(notes[10], "Bingo - Batwoman - S - Spend 40 Gotham Bat Emblems")
        self.assertEqual(notes[11], "Bingo - Batwoman - S - Clear Elseworld 5 times")
        self.assertEqual(notes[12], "Bingo - Batwoman - S - Challenge any Evil Falls enemy 5 times")
        self.assertEqual(notes[13], "Bingo - Batwoman - S - Win 20 Times in The Arena")
        self.assertEqual(notes[14], "Bingo - Batwoman - S - Collect Squad Dispatch rewards 30 times")
        self.assertEqual(notes[15], "Bingo - Batwoman - S - Recruit 100 Times in Limited Recruitment")

    def test_task_info_uses_matching_condition_params_and_destinations(self):
        class Config:
            task_base_id = "5242000"
            hero_name = "Batwoman"
            rerun = False
            bingo_token1_name = "Gotham Bat Emblem"
            bingo_token2_name = "Crimson Bat Emblem"
            bingo_token1_id = "11114052"
            task_reward_d_id = "19130001"
            task_reward_d_other_id = "19120572"
            task_reward_d_tenth_id = "19120549"
            task_reward_s_id = "19120573"
            bingo_token2_id = "11114053"
            gacha_type_id = "155"
            gacha_jump_id = "1665"
            ally_id = "13229"

        rows = make_task_info_rows(Config())

        self.assertEqual(len(rows), 20)
        self.assertEqual(rows[0][5:8], ["103", "8", "11114052"])
        self.assertEqual(rows[0][15], "19130001")
        self.assertEqual(rows[1][5:8], ["313", "1", ""])
        self.assertEqual(rows[1][22], "105")
        self.assertEqual(rows[11][5:8], ["313", "5", ""])
        self.assertEqual(rows[12][5:8], ["74", "5", ""])
        self.assertEqual(rows[12][22], "800")
        self.assertEqual(rows[13][5:7], ["45", "20"])
        self.assertEqual(rows[14][5:7], ["105", "30"])
        self.assertEqual(rows[15][5:8], ["93", "100", "155"])
        self.assertEqual(rows[15][22], "1665")

    def test_generation_reads_bingo_rewards_and_token_text_from_target(self):
        with tempfile.TemporaryDirectory() as target_dir:
            os.makedirs(os.path.join(target_dir, "Language"))
            reward_header = ["Key", "RewardID", "O", "HitType", "Weight", "RuleParams", "Content", "Quantity"]
            reward_data = [
                ["9120201", "19120201", "Bingo slot reward S12 Batwoman", "1", "", "", "1112133", "1"],
                ["9102501", "19102501", "Bingo reward S12 Batwoman - Row 1", "1", "", "", "1120015", "3"],
                ["9102502", "19102502", "Bingo reward S12 Batwoman - Row 2", "1", "", "", "1120016", "5"],
                ["9102503", "19102503", "Bingo reward S12 Batwoman - Row 3", "1", "", "", "111202", "500"],
                ["9102504", "19102504", "Bingo reward S12 Batwoman - Col 1", "1", "", "", "1120015", "3"],
                ["9102505", "19102505", "Bingo reward S12 Batwoman - Col 2", "1", "", "", "1120016", "3"],
                ["9102506", "19102506", "Bingo reward S12 Batwoman - Col 3", "1", "", "", "111202", "500"],
            ]
            with open(os.path.join(target_dir, "Reward.csv"), "w", encoding="utf-8-sig", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(reward_header)
                writer.writerow([""] * len(reward_header))
                writer.writerow([""] * len(reward_header))
                writer.writerows(reward_data)
            with open(os.path.join(target_dir, "Language", "SourceItemDesc.csv"), "w", encoding="utf-8-sig", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["Key", "Module", "Explanation", "en", "Version"])
                writer.writerow(["ItemName11114052", "Batwoman Event", "Token", "Gotham Bat Emblem", ""])
                writer.writerow(["ItemName11114053", "Batwoman Event", "Token", "Crimson Bat Emblem", ""])

            reward_rows = [
                RewardRow("19120572", "Reward 1 Bingo - Token 1 - Batwoman", "11114052", "1"),
                RewardRow("19120573", "Reward 2 Bingo - Token 2 - Batwoman", "11114053", "1"),
                RewardRow("19130001", "Bingo daily Diamond reward - Batwoman", "111202", "100"),
                RewardRow("19130001", "Bingo daily Diamond reward - Batwoman", "111202", "100"),
                RewardRow("19130002", "Bingo recruit reward - Batwoman", "1112135", "1"),
                RewardRow("1930001033", "Bingo Full Board Reward - Batwoman Fragments", "1113229", "40"),
            ]
            config = build_config_from_gui(
                {
                    "target_dir": target_dir,
                    "hero_name": "Batwoman",
                    "ally_id": "13229",
                    "bingo_activity_id": "1025",
                    "newhero_activity_id": "2025",
                    "task_base_id": "5242000",
                    "bingo_token1_id": "11114052",
                    "bingo_token2_id": "11114053",
                    "gacha_type_id": "155",
                    "gacha_jump_id": "1665",
                },
                {"generate_task_files": True},
            )

            outputs = make_output_rows(config, reward_rows)

            self.assertEqual([row[4] for row in outputs["ActivityBingoStamp.csv"]], ["8", "2", "8", "3", "8", "3", "8", "2", "8"])
            self.assertTrue(all(row[5] == "19120201" for row in outputs["ActivityBingoStamp.csv"]))
            self.assertEqual([row[3] for row in outputs["ActivityBingoReward.csv"]], [
                "19102501", "19102502", "19102503", "19102504", "19102505", "19102506", "1930001033"
            ])
            self.assertIn("Spend 8 Gotham Bat Emblems", outputs["TaskActivity.csv"][0][2])
            self.assertEqual(outputs["TaskInfo.csv"][0][15], "19130001")
            self.assertEqual(outputs["TaskInfo.csv"][9][15], "19130002")
            self.assertEqual(outputs["TaskInfo.csv"][1][15], "19120572")
            self.assertEqual(outputs["TaskInfo.csv"][10][15], "19120573")

            config.task_reward_d_id = ""
            config.task_reward_d_tenth_id = ""
            incomplete_reward_rows = [
                row for row in reward_rows
                if (row.item_id, row.quantity) not in {("111202", "100"), ("1112135", "1")}
            ]
            with self.assertRaisesRegex(ValueError, "No reward for 100 Diamonds"):
                make_output_rows(config, incomplete_reward_rows)


if __name__ == "__main__":
    unittest.main()
