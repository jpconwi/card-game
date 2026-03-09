# models/player.py
import json


class Player:
    def __init__(self, player_id, player_type='human'):
        self.player_id = player_id
        self.player_type = player_type
        self.hand = []
        self.is_unggoy = False

    def add_card(self, card):
        """Add a card to player's hand"""
        self.hand.append(card)

    def remove_card(self, card):
        """Remove a card from player's hand"""
        for i, c in enumerate(self.hand):
            if c.rank == card.rank and c.suit == card.suit:
                return self.hand.pop(i)
        return None

    def find_pairs(self):
        """Find and remove all pairs from hand"""
        rank_counts = {}
        pairs_removed = []

        # First, find all cards that can be paired
        cards_to_remove = []

        # Count cards by rank
        for card in self.hand:
            rank = card.rank
            rank_counts[rank] = rank_counts.get(rank, 0) + 1

        # Find pairs (cards with same rank)
        for rank, count in rank_counts.items():
            if count >= 2:
                # Remove two cards of this rank
                removed = 0
                for card in self.hand[:]:  # Iterate over a copy
                    if card.rank == rank and removed < 2:
                        self.hand.remove(card)
                        pairs_removed.append(card)
                        removed += 1

        return pairs_removed

    def get_hand_size(self):
        return len(self.hand)

    def to_dict(self):
        return {
            'player_id': self.player_id,
            'player_type': self.player_type,
            'hand': [card.to_dict() for card in self.hand],
            'is_unggoy': self.is_unggoy,
            'hand_size': len(self.hand)
        }

    @classmethod
    def from_dict(cls, data):
        """Create player from dictionary"""
        from .card import Card  # Import here to avoid circular imports
        player = cls(data['player_id'], data['player_type'])
        player.hand = [Card.from_dict(c) for c in data['hand']]
        player.is_unggoy = data['is_unggoy']
        return player