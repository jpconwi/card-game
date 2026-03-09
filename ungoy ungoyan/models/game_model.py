# models/game_model.py
import random
import json
from .card import Card
from .player import Player


class GameModel:
    def __init__(self, game_id=None, ai_difficulty='medium'):
        self.game_id = game_id
        self.ai_difficulty = ai_difficulty
        self.players = []
        self.current_player = 0
        self.secret_card = None
        self.deck = []
        self.move_history = []
        self.game_over = False

    def initialize_game(self, num_players=2):
        """Initialize a new game"""
        # Create deck
        self.deck = [Card(rank, suit) for suit in Card.suits for rank in Card.ranks]
        random.shuffle(self.deck)

        # Remove secret card
        self.secret_card = self.deck.pop()

        # Create players
        self.players = [Player(i, 'human' if i == 0 else 'ai') for i in range(num_players)]

        # Deal cards
        while self.deck:
            for player in self.players:
                if self.deck:
                    player.add_card(self.deck.pop())

        # Initial pair removal
        for player in self.players:
            player.find_pairs()

        # Set first player
        self.current_player = 0

        return self.get_game_state()

    def draw_card(self, from_player_idx, to_player_idx):
        """Player draws a card from another player"""
        if self.game_over:
            return None

        from_player = self.players[from_player_idx]
        to_player = self.players[to_player_idx]

        if len(from_player.hand) == 0:
            return None

        # Draw random card from from_player's hand
        card_idx = random.randint(0, len(from_player.hand) - 1)
        drawn_card = from_player.hand[card_idx]
        from_player.remove_card(drawn_card)
        to_player.add_card(drawn_card)

        # Check for pairs
        pairs_discarded = to_player.find_pairs()

        # Record move
        move = {
            'from_player': from_player_idx,
            'to_player': to_player_idx,
            'card_drawn': str(drawn_card),
            'pairs_discarded': [str(card) for card in pairs_discarded]
        }
        self.move_history.append(move)

        # Check if game is over
        self.check_game_over()

        # Switch to next player if game not over
        if not self.game_over:
            self.next_player()

        return move

    def next_player(self):
        """Move to next player with cards"""
        if self.game_over:
            return

        original_player = self.current_player
        while True:
            self.current_player = (self.current_player + 1) % len(self.players)
            if self.players[self.current_player].get_hand_size() > 0:
                break
            if self.current_player == original_player:
                self.game_over = True
                break

    def check_game_over(self):
        """Check if game is over (only one player has cards)"""
        players_with_cards = [p for p in self.players if p.get_hand_size() > 0]

        if len(players_with_cards) <= 1:
            self.game_over = True
            if players_with_cards:
                players_with_cards[0].is_unggoy = True
            return True
        return False

    def get_game_state(self):
        """Get current game state for view"""
        return {
            'game_id': self.game_id,
            'players': [p.to_dict() for p in self.players],
            'current_player': self.current_player,
            'game_over': self.game_over,
            'ai_difficulty': self.ai_difficulty,
            'move_history': self.move_history[-5:],  # Last 5 moves
            'secret_card': str(self.secret_card) if self.secret_card else None
        }

    def to_json(self):
        """Convert game state to JSON for database"""
        state = {
            'players': [p.to_dict() for p in self.players],
            'current_player': self.current_player,
            'secret_card': self.secret_card.to_dict() if self.secret_card else None,
            'move_history': self.move_history,
            'game_over': self.game_over,
            'ai_difficulty': self.ai_difficulty
        }
        return json.dumps(state)

    @classmethod
    def from_json(cls, json_str, game_id):
        """Recreate game from JSON"""
        from .card import Card
        from .player import Player

        data = json.loads(json_str)
        game = cls(game_id, data.get('ai_difficulty', 'medium'))

        # Recreate players
        for p_data in data['players']:
            player = Player(p_data['player_id'], p_data['player_type'])
            player.hand = [Card.from_dict(c) for c in p_data['hand']]
            player.is_unggoy = p_data['is_unggoy']
            game.players.append(player)

        game.current_player = data['current_player']
        if data['secret_card']:
            game.secret_card = Card.from_dict(data['secret_card'])
        game.move_history = data['move_history']
        game.game_over = data['game_over']

        return game