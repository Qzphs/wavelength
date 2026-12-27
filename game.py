import itertools
import random

EXHAUSTED_PREFIX = "#"


class WordManager:

    def __init__(self):
        self.available: list[str] = []
        self.exhausted: list[str] = []

    def load(self, filename: str):
        """
        Replace words with contents of file.

        Exhausted words should be prefixed by the # symbol.
        """
        with open(filename) as file:
            words = file.read().splitlines()
        self.available.clear()
        self.exhausted.clear()
        for word in words:
            if word.startswith(EXHAUSTED_PREFIX):
                self.exhausted.append(word.removeprefix(EXHAUSTED_PREFIX).strip())
            else:
                self.available.append(word)

    def random(self):
        """
        Return a random available word.

        Words chosen by this method become exhausted. If there is no
        available word, all exhausted words become available again.
        """
        if not self.available:
            self.available.extend(self.exhausted)
            self.exhausted.clear()
        word = random.choice(self.available)
        self.available.remove(word)
        self.exhausted.append(word)
        return word

    def save(self, filename: str):
        """
        Write words to file.

        Exhausted words are prefixed by the # symbol. Words are sorted
        before being written.
        """
        available = sorted(self.available)
        exhausted = sorted(self.exhausted)
        words: list[str] = []
        while available and exhausted:
            if available[-1] > exhausted[-1]:
                words.append(available.pop())
            else:
                words.append(EXHAUSTED_PREFIX + " " + exhausted.pop())
        words.extend(reversed(available))
        words.extend(EXHAUSTED_PREFIX + " " + word for word in reversed(exhausted))

        with open(filename, "w") as file:
            file.write("\n".join(reversed(words)))
            file.write("\n")


words = WordManager()
words.load("words.txt")


class InvalidActionError(Exception):
    pass


Player = str


class Round:

    def __init__(self, word: str, number: int, host: Player):
        self.word = word
        self.number = number
        self.host = host
        self.guesses: dict[Player, int] = {}

    @classmethod
    def random(self, host: Player):
        return Round(words.random(), random.randint(0, 100), host)

    def guess(self, player: Player, guess: int):
        """
        Make a guess for player.

        The host isn't allowed to guess; InvalidActionError is raised in
        this case.
        """
        if player == self.host:
            raise InvalidActionError("host cannot guess")
        self.guesses[player] = guess

    def score(self, player: Player):
        """
        Return player's score for this round.

        The host's score is the absolute difference between their number
        and the closest guess.

        The score of any other player is the absolute difference between
        the host's number and their guess.
        """
        if not self.guesses:
            return 0
        if player == self.host:
            return min(abs(self.number - guess) for guess in self.guesses.values())
        return abs(self.number - self.guesses[player])

    def scores(self):
        """
        Return a dictionary of all players' scores for this round.

        The host's score is the absolute difference between their number
        and the closest guess.

        The score of any other player is the absolute difference between
        the host's number and their guess.
        """
        return {
            player: self.score(player)
            for player in itertools.chain((self.host,), self.guesses.keys())
        }


class Game:

    def __init__(self):
        self.rounds: list[Round] = []

    def new_round(self, player: Player):
        self.rounds.append(Round.random(player))

    def guess(self, player: Player, number: int):
        if not self.rounds:
            raise InvalidActionError("no round to guess on")
        self.rounds[-1].guess(player, number)

    def scores(self):
        result: dict[Player, int] = {}
        for round in self.rounds:
            for player, score in round.scores().items():
                result[player] = result.get(player, 0) + score
        return result
