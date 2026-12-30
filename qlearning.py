"""Tabular Q-learning for the nine squares of a Tic-Tac-Toe board."""


class QLearning:
    def __init__(self, alpha=0.2, gamma=0.95):
        self.alpha = alpha
        self.gamma = gamma
        self.table = {}

    def get_q_value(self, state, action):
        row = self.table.get("".join(state))
        return row[action] if row else 0.0

    def choose_action(self, state, legal, rng, epsilon=0.0):
        if not legal:
            raise ValueError("No legal moves")
        if epsilon and rng.random() < epsilon:
            return rng.choice(legal)
        values = {a: self.get_q_value(state, a) for a in legal}
        best = max(values.values())
        return rng.choice([a for a in legal if values[a] == best])

    def learn(self, state, action, reward, next_state, next_legal):
        # A terminal state has no legal actions, so its future value is zero.
        future = max((self.get_q_value(next_state, a) for a in next_legal), default=0.0)
        row = self.table.setdefault("".join(state), [0.0] * 9)
        row[action] += self.alpha * (reward + self.gamma * future - row[action])
