"""Run from the project root with python3 -m unittest discover -s tests -v."""

import json
import random
import tempfile
import unittest
from pathlib import Path

from main import PLAYERS, evaluate, exploration_rate, play_game, train
from qlearning import QLearning
from tictactoe import TicTacToe


class LearningTests(unittest.TestCase):
    def test_rules_and_draw(self):
        for moves, expected in [([0, 3, 1, 4, 2], "O"),
                                ([0, 1, 2, 4, 3, 7], "X"),
                                ([0, 1, 2, 4, 3, 5, 7, 6, 8], "Draw")]:
            game = TicTacToe()
            self.assertEqual(game.current_player, "O")
            for move in moves:
                self.assertIn(move, game.available_moves())
                game.make_move(move)
            self.assertEqual(game.check_winner(), expected)
            self.assertEqual(game.available_moves(), [])

    def test_final_exploration_stage(self):
        for step, expected in [(0, 1), (0.5, 0.6), (0.75, 0.45), (0.9, 0.2),
                               (0.95, 0.15), (1.0, 0.1)]:
            self.assertAlmostEqual(exploration_rate(step), expected)

    def test_greedy_action_excludes_occupied_squares(self):
        agent = QLearning()
        state = "O        "
        agent.table[state] = [100, 1, 4, 0, 0, 0, 0, 0, 0]
        self.assertEqual(agent.choose_action(state, [1, 2], random.Random(1)), 2)
        with self.assertRaises(ValueError):
            agent.choose_action(state, [], random.Random(1))

    def test_future_value_only_uses_legal_actions_and_stops_at_terminal(self):
        agent = QLearning(alpha=0.5, gamma=0.8)
        state, following = " " * 9, "OX       "
        agent.table[following] = [99, 100, 5, 1, 0, 0, 0, 0, 0]
        agent.learn(state, 0, 2, following, [2, 3])
        self.assertAlmostEqual(agent.get_q_value(state, 0), 3)
        agent.learn(state, 0, -1, following, [])
        self.assertAlmostEqual(agent.get_q_value(state, 0), 1)

    def test_updates_both_players_and_keeps_original_draw_rewards(self):
        class OrderedAgent(QLearning):
            def choose_action(self, state, legal, rng, epsilon=0):
                return sequence[9 - len(legal)]

        for sequence, rewards in [([0, 3, 1, 4, 2], (50, -100)),
                                  ([0, 1, 2, 4, 3, 7], (-100, 50)),
                                  ([0, 1, 2, 4, 3, 5, 7, 6, 8], (-10, 10))]:
            agents = {p: OrderedAgent(alpha=1) for p in PLAYERS}
            play_game(agents, random.Random(0), train=True)
            for player, reward in zip(PLAYERS, rewards):
                values = [q for row in agents[player].table.values() for q in row if q]
                self.assertEqual(values, [reward])

    def test_evaluation_does_not_train(self):
        agents = {p: QLearning() for p in PLAYERS}
        scores = evaluate(agents, seed=2, games=20)
        for p in PLAYERS:
            self.assertEqual(sum(scores[p].values()), 20)
            self.assertFalse(agents[p].table)


class TrainingTests(unittest.TestCase):
    def test_one_episode_and_invalid_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "one"
            with self.assertRaises(ValueError):
                train(episodes=0, output=dest)
            with self.assertRaises(ValueError):
                train(eval_games=0, output=dest)
            self.assertFalse(dest.exists())
            train(episodes=1, output=dest, eval_games=1)
            self.assertTrue((dest / "models/1_O.json").is_file())
            self.assertTrue((dest / "models/1_X.json").is_file())
            self.assertFalse(list(dest.rglob("*.pkl")))
            rates = json.loads((dest / "win_rate_data.json").read_text())
            self.assertEqual(sum(rates["1"].values()), 1)

    def test_same_seed_reproduces_summary_metrics_and_legal_replays(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a", Path(tmp) / "b"
            for dest in (a, b):
                train(episodes=57, seed=99, output=dest, eval_games=12)
            for name in ["summary.json", "win_rate_data.json", "replays.json",
                         "q_values_first_step.json", "q_values_interesting_states.json"]:
                self.assertEqual((a / name).read_bytes(), (b / name).read_bytes())
            records = json.loads((a / "replays.json").read_text())
            self.assertEqual(len(records), 25)
            self.assertEqual(records[-1]["episode"], 57)
            for record in records:
                game = TicTacToe()
                for move in record["moves"]:
                    self.assertIn(move, game.available_moves())
                    game.make_move(move)
                self.assertEqual(game.check_winner(), record["winner"])


if __name__ == "__main__":
    unittest.main()
