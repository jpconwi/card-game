# models/card.py
class Card:
    suits = ['Hearts', 'Diamonds', 'Clubs', 'Spades']
    ranks = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']

    def __init__(self, rank, suit):
        self.rank = rank
        self.suit = suit

    def __eq__(self, other):
        if isinstance(other, Card):
            return self.rank == other.rank
        return False

    def __hash__(self):
        return hash((self.rank, self.suit))

    def __str__(self):
        if self.rank == '10':
            return f"10{self.suit[0]}"
        return f"{self.rank}{self.suit[0]}"

    def to_dict(self):
        return {'rank': self.rank, 'suit': self.suit}

    @classmethod
    def from_dict(cls, data):
        return cls(data['rank'], data['suit'])