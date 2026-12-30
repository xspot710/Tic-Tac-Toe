# Tic-Tac-Toe · Q-learning through self-play

Two Q-learning agents play Tic-Tac-Toe against each other. The trainer tracks Q-values for all nine opening squares and records self-play outcomes. Evaluation pairs each trained side with a uniformly random opponent.

[Watch the original gameplay recording](TTT_gameplay_video.mp4) · [Open the replay notebook](TTT_training_video.ipynb)

## Run the experiment

From the project root, use Python 3.10 or later. Training, evaluation and tests only need the standard library.

```sh
python3 main.py
python3 -m unittest discover -s tests -v
```

The default run trains for 5,000 episodes with seed 42, then plays 200 evaluation games per role. The following command runs a longer experiment in a separate directory.

```sh
python3 main.py --episodes 20000 --seed 42 --eval-games 500 --output runs/longer
```

The trainer writes to `runs/latest/` by default. Reusing an output directory replaces files with matching names. Choose a fresh directory to keep each experiment separate.

## Read the results

In `summary.json`, the outer key under `vs_random` identifies the trained side. The inner counts show which side won or whether the game ended in a draw. Evaluation turns exploration off, breaks ties randomly and leaves both tables unchanged.

One run of the revised trainer on Python 3.13.3 with seed 42 and 5,000 training episodes produced the following counts.

| Trained side | Wins | Draws | Losses |
| --- | ---: | ---: | ---: |
| O (first move) | 190 | 5 | 5 |
| X (second move) | 152 | 24 | 24 |

These counts describe one seed against a random opponent. An optimal opponent would be a different test.

- `win_rate_data.json` records self-play outcomes over successive training windows, indexed by the last completed episode in each window.
- `q_values_first_step.json` and `q_values_interesting_states.json` track all nine opening choices and two mid-game positions.
- `models/` holds up to 25 pairs of JSON snapshots per run. A key is a nine-character board in row-major order, with spaces for unoccupied squares. Each value lists Q-values for squares 0 through 8.
- `replays.json` records the moves and winner of a greedy self-play game at each checkpoint. Replay sampling uses an independent random stream.

## How the players learn

O moves first. Each player updates its previous move when its next turn arrives, using only the legal moves after the opponent's response. At the end of a game both players get their final reward, with no future value added.

| Outcome | O reward | X reward |
| --- | ---: | ---: |
| O wins | +50 | −100 |
| X wins | −100 | +50 |
| Draw | −10 | +10 |

The revised trainer retains the original asymmetric draw rewards. Its final exploration phase begins at 90% of the training run. This replaces an unreachable threshold of 9.0 in the original progress check. The learning rate is 0.2 and the discount factor is 0.95. Exploration starts at 1.0 and falls linearly to 0.60 at 50%, 0.45 at 75%, 0.20 at 90% and 0.10 at the end.

## Optional video

Install Pillow and Jupyter in your Python environment. Install FFmpeg with the `libx264` encoder and make sure `ffmpeg` is on your PATH.

```sh
python3 -m pip install Pillow notebook
python3 -m notebook TTT_training_video.ipynb
```

After training, run the notebook from the project root. For a custom output directory, point `run` at that directory. The notebook renders the recorded moves at two frames per second and writes `gameplay_video.mp4` inside the run directory.

## Project history

The original README credits Yen-Hsu.C as the primary developer and mentions suggestions from GPT-3. The original recording, image frames and pickle files remain as historical artifacts. The current trainer uses a new tabular Q-learning implementation because the original module was missing. Training starts from empty tables. Neither training nor replay reads the old pickle files.

[MIT License](LICENSE)
