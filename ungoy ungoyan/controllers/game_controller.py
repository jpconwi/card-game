# controllers/game_controller.py
from models.game_model import GameModel
from database.db_manager import DatabaseManager
from algorithms.expectimax import ExpectimaxAI


class GameController:
    def __init__(self):
        self.db = DatabaseManager()
        self.current_game = None
        self.ai_player = None
        self.move_count = 0

    def new_game(self, num_players=2, ai_difficulty='medium'):
        """Start a new game"""
        self.current_game = GameModel(ai_difficulty=ai_difficulty)
        self.current_game.initialize_game(num_players)
        self.ai_player = ExpectimaxAI(ai_difficulty)
        self.move_count = 0

        # Save to database
        game_id = self.db.save_game(self.current_game)
        self.current_game.game_id = game_id

        print(f"New game created with ID: {game_id}")
        return self.current_game.get_game_state()

    def human_move(self, from_player_idx):
        """Process human player's move"""
        if not self.current_game:
            return {'error': 'No active game'}

        if self.current_game.game_over:
            return {'error': 'Game is already over'}

        if self.current_game.current_player != 0:
            return {'error': 'Not your turn'}

        # Validate move
        if from_player_idx == 0:
            return {'error': 'Cannot draw from yourself'}

        if self.current_game.players[from_player_idx].get_hand_size() == 0:
            return {'error': 'That player has no cards'}

        # Execute move
        move = self.current_game.draw_card(from_player_idx, 0)

        if move:
            self.move_count += 1
            # Save move to database
            self.db.save_move(
                self.current_game.game_id,
                0,  # human player
                move['card_drawn'],
                move['pairs_discarded'],
                self.move_count
            )

            # Save updated game state
            self.db.save_game(self.current_game)

            return {
                'success': True,
                'move': move,
                'game_state': self.current_game.get_game_state()
            }

        return {'error': 'Invalid move'}

    def ai_move(self):
        """Make AI move"""
        if not self.current_game:
            return {'error': 'No active game'}

        if self.current_game.game_over:
            return {'error': 'Game is already over'}

        if self.current_game.current_player != 1:
            return {'error': 'Not AI turn'}

        # Get AI decision
        game_state = self.current_game.get_game_state()
        target_player = self.ai_player.get_move(game_state, 1)

        if target_player is None:
            return {'error': 'No valid moves'}

        # Execute move
        move = self.current_game.draw_card(target_player, 1)

        if move:
            self.move_count += 1
            # Save move to database
            self.db.save_move(
                self.current_game.game_id,
                1,  # AI player
                move['card_drawn'],
                move['pairs_discarded'],
                self.move_count
            )

            # Save AI analysis (simplified)
            self.db.save_ai_analysis(
                self.current_game.game_id,
                self.move_count,
                {'target': target_player},
                move['card_drawn'],
                0.85  # confidence
            )

            # Save updated game state
            self.db.save_game(self.current_game)

            return {
                'success': True,
                'move': move,
                'game_state': self.current_game.get_game_state()
            }

        return {'error': 'AI move failed'}

    def load_game(self, game_id):
        """Load a saved game"""
        self.current_game = self.db.load_game(game_id)
        if self.current_game:
            self.ai_player = ExpectimaxAI(self.current_game.ai_difficulty)
            self.move_count = len(self.current_game.move_history)
            print(f"Loaded game {game_id} with {self.move_count} moves")
            return self.current_game.get_game_state()
        return None

    def get_game_state(self):
        """Get current game state"""
        if self.current_game:
            return self.current_game.get_game_state()
        return None

    def get_game_history(self):
        """Get game history"""
        return self.db.get_game_history()