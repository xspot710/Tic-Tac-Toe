"""Train two independent Q-learning players by self-play."""

import argparse
import json
import random
from collections import Counter
from pathlib import Path

from qlearning import QLearning
from tictactoe import TicTacToe

DEFAULT_OUTPUT = Path(__file__).resolve().parent / "runs" / "latest"
PLAYERS = ("O", "X")
RESULTS = (*PLAYERS, "Draw")
REWARDS = {
    "O": {"O": 50, "X": -100},
    "X": {"O": -100, "X": 50},
    "Draw": {"O": -10, "X": 10},
}
# The original positions used to inspect opening and mid-game values.
PROBES = {"O": "OOX X    ", "X": "OOXOX    "}


def exploration_rate(progress):
    """Linearly interpolate the exploration rate between training milestones."""
    knots = ((0.0, 1.0), (0.50, 0.60), (0.75, 0.45), (0.90, 0.20), (1.0, 0.10))
    for (start, high), (end, low) in zip(knots, knots[1:]):
        if progress < end:
            return high + (low - high) * (progress - start) / (end - start)
    return knots[-1][1]


def play_game(agents, rng, *, train=False, epsilon=0.0):
    """Play a game. During evaluation a missing player acts uniformly at random."""
    game = TicTacToe()
    previous = {}
    moves = []
    while (result := game.check_winner()) is None:
        player = game.current_player
        state = "".join(game.board)
        legal = game.available_moves()
        agent = agents.get(player)
        # Bootstrap on the same player's next turn, after the opponent moved.
        if train and player in previous:
            agent.learn(*previous[player], 0, state, legal)
        action = agent.choose_action(state, legal, rng, epsilon) if agent else rng.choice(legal)
        previous[player] = (state, action)
        moves.append(action)
        game.make_move(action)

    if train:
        for player in PLAYERS:
            agents[player].learn(*previous[player], REWARDS[result][player], game.board, [])
    return result, moves


def evaluate(agents, seed, games):
    """Evaluate each trained role against a fresh random opponent, without learning."""
    scores = {}
    for player in PLAYERS:
        rng = random.Random(seed)
        counts = Counter(play_game({player: agents[player]}, rng)[0] for _ in range(games))
        scores[player] = {key: counts[key] for key in RESULTS}
    return scores


def write_json(path, data):
    path.write_text(json.dumps(data, sort_keys=True) + "\n", encoding="utf-8")


def train(episodes=5000, seed=42, output=DEFAULT_OUTPUT, eval_games=200):
    if episodes < 1 or eval_games < 1:
        raise ValueError("episodes and eval_games must be positive")
    output = Path(output)
    models = output / "models"
    models.mkdir(parents=True, exist_ok=True)
    agents = {p: QLearning() for p in PLAYERS}
    rng = random.Random(seed)
    replay_rng = random.Random(seed + 1)
    counts = Counter()
    rates, openings, positions, replays = {}, {}, {}, []
    interval = (episodes + 999) // 1000
    # Up to 25 samples, always including the final episode, even for a short run.
    checkpoints = {(i * episodes + 24) // 25 for i in range(1, 26)}

    for step in range(1, episodes + 1):
        epsilon = exploration_rate((step - 1) / max(1, episodes - 1))
        result, _ = play_game(agents, rng, train=True, epsilon=epsilon)
        counts[result] += 1

        if step % interval == 0 or step == episodes:
            n = sum(counts.values())
            rates[step] = {key: round(counts[key] / n, 6) for key in RESULTS}
            counts.clear()
            openings[step] = {i: agents["O"].get_q_value(" " * 9, i) for i in range(9)}
            for player, state in PROBES.items():
                positions[f"{player}_{step}"] = {
                    i: agents[player].get_q_value(state, i)
                    for i, cell in enumerate(state) if cell == " "
                }

        if step in checkpoints:
            for player in PLAYERS:
                write_json(models / f"{step}_{player}.json", agents[player].table)
            winner, moves = play_game(agents, replay_rng)
            replays.append({"episode": step, "moves": moves, "winner": winner})

    summary = {
        "episodes": episodes,
        "seed": seed,
        "eval_games_per_role": eval_games,
        "vs_random": evaluate(agents, seed + 2, eval_games),
    }
    write_json(output / "win_rate_data.json", rates)
    write_json(output / "q_values_first_step.json", openings)
    write_json(output / "q_values_interesting_states.json", positions)
    write_json(output / "replays.json", replays)
    write_json(output / "summary.json", summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episodes", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--eval-games", type=int, default=200, help="games against random per role")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    if args.episodes < 1 or args.eval_games < 1:
        parser.error("--episodes and --eval-games must be positive")
    result = train(args.episodes, args.seed, args.output, args.eval_games)
    print(json.dumps(result, indent=2))
    print(f"Results saved to {args.output}")


if __name__ == "__main__":
    main()
