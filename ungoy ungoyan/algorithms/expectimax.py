# algorithms/expectimax.py
import random
import math
from collections import Counter


class ExpectimaxAI:
    def __init__(self, difficulty='medium'):
        self.difficulty = difficulty
        self.difficulty_levels = {
            'easy': {'depth': 2, 'exploration': 0.3},
            'medium': {'depth': 4, 'exploration': 0.1},
            'hard': {'depth': 6, 'exploration': 0.0}
        }

    def get_move(self, game_state, player_idx):
        """Determine best move using expectimax"""
        settings = self.difficulty_levels[self.difficulty]

        # Get all possible moves (which player to draw from)
        possible_targets = []
        for i, player in enumerate(game_state['players']):
            if i != player_idx and player['hand_size'] > 0:
                possible_targets.append(i)

        if not possible_targets:
            return None

        # If easy difficulty, sometimes make random move
        if random.random() < settings['exploration']:
            return random.choice(possible_targets)

        # Evaluate each possible target using expectimax
        best_value = -math.inf
        best_target = possible_targets[0]

        for target in possible_targets:
            value = self.expectimax(game_state, player_idx, target,
                                    settings['depth'], True)
            if value > best_value:
                best_value = value
                best_target = target

        return best_target

    def expectimax(self, game_state, current_player, target_player, depth, is_max_node):
        """
        Expectimax algorithm for Unggoy-Ungguyan

        MAX nodes: AI's decision (which player to draw from)
        CHANCE nodes: Random card draw outcomes
        """
        if depth == 0 or self.is_terminal(game_state):
            return self.evaluate_state(game_state, current_player)

        if is_max_node:
            # MAX node - AI chooses target player
            max_value = -math.inf
            possible_targets = []

            for i, player in enumerate(game_state['players']):
                if i != current_player and player['hand_size'] > 0:
                    possible_targets.append(i)

            for target in possible_targets:
                # For each possible target, evaluate through chance node
                value = self.expectimax(game_state, current_player, target,
                                        depth - 1, False)
                max_value = max(max_value, value)

            return max_value

        else:
            # CHANCE node - Random card draw outcomes
            target_player_state = game_state['players'][target_player]
            if target_player_state['hand_size'] == 0:
                return 0

            expected_value = 0
            hand = target_player_state['hand']

            # For each card that could be drawn
            for card in hand:
                # Probability of drawing this specific card
                prob = 1.0 / target_player_state['hand_size']

                # Simulate the draw
                new_state = self.simulate_draw(game_state, current_player,
                                               target_player, card)

                # Recursively evaluate
                value = self.expectimax(new_state, current_player, None,
                                        depth - 1, True)
                expected_value += prob * value

            return expected_value

    def simulate_draw(self, game_state, current_player, target_player, drawn_card):
        """Simulate a card draw and its consequences"""
        import copy
        new_state = copy.deepcopy(game_state)

        # Remove card from target player
        target_hand = new_state['players'][target_player]['hand']
        for i, card in enumerate(target_hand):
            if card['rank'] == drawn_card['rank'] and card['suit'] == drawn_card['suit']:
                target_hand.pop(i)
                break

        # Add card to current player
        new_state['players'][current_player]['hand'].append(drawn_card)

        # Check for pairs in current player's hand
        self.check_and_remove_pairs(new_state, current_player)

        # Update hand sizes
        for player in new_state['players']:
            player['hand_size'] = len(player['hand'])

        return new_state

    def check_and_remove_pairs(self, game_state, player_idx):
        """Remove pairs from player's hand"""
        player = game_state['players'][player_idx]
        hand = player['hand']

        # Count cards by rank
        rank_counts = {}
        for card in hand:
            rank_counts[card['rank']] = rank_counts.get(card['rank'], 0) + 1

        # Remove pairs
        new_hand = []
        for card in hand:
            if rank_counts[card['rank']] >= 2:
                rank_counts[card['rank']] -= 1
            else:
                new_hand.append(card)

        player['hand'] = new_hand

    def evaluate_state(self, game_state, ai_player_idx):
        """Evaluate how good the state is for the AI"""
        ai_player = game_state['players'][ai_player_idx]
        ai_hand_size = ai_player['hand_size']

        # Base evaluation: smaller hand is better
        score = -ai_hand_size * 10

        # Bonus for having pairs (potential to discard)
        ranks = [card['rank'] for card in ai_player['hand']]
        rank_counts = Counter(ranks)
        pairs_potential = sum(1 for count in rank_counts.values() if count >= 2)
        score += pairs_potential * 5

        # Penalty for opponents with small hands (they're closer to winning)
        for i, player in enumerate(game_state['players']):
            if i != ai_player_idx and player['hand_size'] < ai_hand_size:
                score -= (ai_hand_size - player['hand_size']) * 3

        # Bonus if game is near end and AI has small hand
        total_cards = sum(p['hand_size'] for p in game_state['players'])
        if total_cards <= 3 and ai_hand_size == 1:
            score += 50  # Very good - AI is about to win

        return score

    def is_terminal(self, game_state):
        """Check if game is in terminal state"""
        players_with_cards = [p for p in game_state['players'] if p['hand_size'] > 0]
        return len(players_with_cards) <= 1