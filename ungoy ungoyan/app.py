# app.py
import os
import sys
import traceback

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, request, jsonify, session
from controllers.game_controller import GameController

app = Flask(__name__,
            template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'views', 'templates'),
            static_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'views', 'static'))
app.secret_key = 'your-secret-key-here'
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.config['DEBUG'] = True

# Create a global game controller (not stored in session)
# This is a simple approach - for production you'd want a more robust solution
game_controller = None


def get_game_controller():
    """Get or create the game controller"""
    global game_controller
    if game_controller is None:
        game_controller = GameController()
    return game_controller


@app.route('/')
def index():
    """Main game page"""
    return render_template('index.html')


@app.route('/api/new_game', methods=['POST'])
def new_game():
    """Start a new game"""
    try:
        data = request.json
        difficulty = data.get('difficulty', 'medium')

        print(f"Starting new game with difficulty: {difficulty}")

        controller = get_game_controller()
        game_state = controller.new_game(
            num_players=2,
            ai_difficulty=difficulty
        )

        print(f"Game started successfully with ID: {game_state.get('game_id')}")

        # Store just the game ID in session
        session['current_game_id'] = game_state.get('game_id')

        return jsonify({
            'success': True,
            'game_state': game_state
        })
    except Exception as e:
        print(f"Error starting game: {str(e)}")
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/move', methods=['POST'])
def make_move():
    """Make a move"""
    try:
        data = request.json
        from_player = data.get('from_player')

        print(f"Making move from player: {from_player}")

        controller = get_game_controller()
        result = controller.human_move(from_player)

        # Update session with current game state if needed
        if result.get('success') and result.get('game_state'):
            session['current_game_id'] = result['game_state'].get('game_id')

        return jsonify(result)
    except Exception as e:
        print(f"Error making move: {str(e)}")
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/ai_move', methods=['POST'])
def ai_move():
    """Make AI move"""
    try:
        print("Making AI move")
        controller = get_game_controller()
        result = controller.ai_move()

        # Update session with current game state if needed
        if result.get('success') and result.get('game_state'):
            session['current_game_id'] = result['game_state'].get('game_id')

        return jsonify(result)
    except Exception as e:
        print(f"Error making AI move: {str(e)}")
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/game_state', methods=['GET'])
def game_state():
    """Get current game state"""
    try:
        controller = get_game_controller()
        game_state = controller.get_game_state()

        return jsonify({
            'success': True,
            'game_state': game_state
        })
    except Exception as e:
        print(f"Error getting game state: {str(e)}")
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/history', methods=['GET'])
def game_history():
    """Get game history"""
    try:
        controller = get_game_controller()
        history = controller.get_game_history()

        return jsonify({
            'success': True,
            'history': history
        })
    except Exception as e:
        print(f"Error getting game history: {str(e)}")
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/load_game/<int:game_id>', methods=['GET'])
def load_game(game_id):
    """Load a specific game"""
    try:
        controller = get_game_controller()
        game_state = controller.load_game(game_id)

        if game_state:
            session['current_game_id'] = game_id
            return jsonify({
                'success': True,
                'game_state': game_state
            })

        return jsonify({
            'success': False,
            'error': 'Game not found'
        })
    except Exception as e:
        print(f"Error loading game: {str(e)}")
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    # Create templates and static folders if they don't exist
    templates_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'views', 'templates')
    static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'views', 'static')

    if not os.path.exists(templates_dir):
        os.makedirs(templates_dir)
    if not os.path.exists(static_dir):
        os.makedirs(static_dir)

    print(f"Template folder: {templates_dir}")
    print(f"Static folder: {static_dir}")

    # Check if index.html exists
    index_path = os.path.join(templates_dir, 'index.html')
    if os.path.exists(index_path):
        print(f"index.html found at: {index_path}")
    else:
        print(f"WARNING: index.html not found at: {index_path}")

    app.run(debug=True, host='0.0.0.0', port=5000)