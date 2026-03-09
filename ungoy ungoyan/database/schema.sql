-- database/schema.sql
CREATE DATABASE IF NOT EXISTS unggoy_ungguyan;
USE unggoy_ungguyan;

CREATE TABLE games (
    game_id INT PRIMARY KEY AUTO_INCREMENT,
    game_state TEXT NOT NULL,
    current_player INT,
    ai_difficulty VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE players (
    player_id INT PRIMARY KEY AUTO_INCREMENT,
    game_id INT,
    player_type ENUM('human', 'ai') DEFAULT 'human',
    hand TEXT,
    is_unggoy BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (game_id) REFERENCES games(game_id)
);

CREATE TABLE moves (
    move_id INT PRIMARY KEY AUTO_INCREMENT,
    game_id INT,
    player_id INT,
    card_drawn VARCHAR(10),
    pairs_discarded TEXT,
    move_number INT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (game_id) REFERENCES games(game_id)
);

CREATE TABLE ai_analysis (
    analysis_id INT PRIMARY KEY AUTO_INCREMENT,
    game_id INT,
    move_number INT,
    expected_values TEXT,
    chosen_move VARCHAR(10),
    confidence FLOAT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (game_id) REFERENCES games(game_id)
);