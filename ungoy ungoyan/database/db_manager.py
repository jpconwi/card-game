# database/db_manager.py
import json


class DatabaseManager:
    def __init__(self, host='localhost', user='root', password='', database='unggoy_ungguyan'):
        # For testing without database, we'll use in-memory storage
        self.games = {}
        self.moves = []
        self.next_id = 1

    def save_game(self, game_model):
        """Save or update game in database"""
        if game_model.game_id is None:
            game_model.game_id = self.next_id
            self.next_id += 1

        self.games[game_model.game_id] = game_model.to_json()
        return game_model.game_id

    def save_move(self, game_id, player_id, card_drawn, pairs_discarded, move_number):
        """Save move to database"""
        self.moves.append({
            'game_id': game_id,
            'player_id': player_id,
            'card_drawn': card_drawn,
            'pairs_discarded': pairs_discarded,
            'move_number': move_number
        })

    def save_ai_analysis(self, game_id, move_number, expected_values, chosen_move, confidence):
        """Save AI decision analysis"""
        pass  # Simplified for testing

    def load_game(self, game_id):
        """Load game from database"""
        from models.game_model import GameModel

        if game_id in self.games:
            return GameModel.from_json(self.games[game_id], game_id)
        return None

    def get_game_history(self, limit=10):
        """Get recent game history"""
        history = []
        for game_id, game_json in list(self.games.items())[-limit:]:
            history.append({
                'game_id': game_id,
                'ai_difficulty': 'medium',
                'move_count': len([m for m in self.moves if m['game_id'] == game_id])
            })
        return history