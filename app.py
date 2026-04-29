import os
import random
from flask import Flask, request, jsonify, send_file

app = Flask(__name__)

# Store game state in memory (simple for 1st year students)
game_state = {
    "secret_number": None,
    "attempts": 0,
    "max_attempts": 7,
    "game_over": False,
    "won": False
}

@app.route("/")
def index():
    return send_file(os.path.join(os.path.dirname(__file__), "index.html"))

@app.route("/new_game", methods=["POST"])
def new_game():
    game_state["secret_number"] = random.randint(1, 100)
    game_state["attempts"] = 0
    game_state["game_over"] = False
    game_state["won"] = False
    return jsonify({"message": "New game started! Guess a number between 1 and 100.", "attempts_left": game_state["max_attempts"]})

@app.route("/guess", methods=["POST"])
def guess():
    data = request.get_json()
    
    if game_state["secret_number"] is None:
        return jsonify({"message": "Start a new game first!", "status": "error"})
    
    if game_state["game_over"]:
        return jsonify({"message": "Game is over! Start a new game.", "status": "error"})

    try:
        user_guess = int(data["guess"])
    except (ValueError, KeyError):
        return jsonify({"message": "Please enter a valid number!", "status": "error"})

    if user_guess < 1 or user_guess > 100:
        return jsonify({"message": "Please guess between 1 and 100!", "status": "error"})

    game_state["attempts"] += 1
    attempts_left = game_state["max_attempts"] - game_state["attempts"]

    # Loop logic: compare guess using if/elif/else
    if user_guess == game_state["secret_number"]:
        game_state["game_over"] = True
        game_state["won"] = True
        return jsonify({
            "message": f"🎉 Correct! You guessed it in {game_state['attempts']} attempts!",
            "status": "won",
            "secret": game_state["secret_number"],
            "attempts": game_state["attempts"]
        })
    elif attempts_left == 0:
        game_state["game_over"] = True
        return jsonify({
            "message": f"😢 Game Over! The number was {game_state['secret_number']}.",
            "status": "lost",
            "secret": game_state["secret_number"],
            "attempts": game_state["attempts"]
        })
    elif user_guess < game_state["secret_number"]:
        hint = "📈 Too Low! Go Higher!"
        if game_state["secret_number"] - user_guess > 20:
            hint = "📈 Way Too Low! Much Higher!"
        return jsonify({
            "message": hint,
            "status": "low",
            "attempts_left": attempts_left
        })
    else:
        hint = "📉 Too High! Go Lower!"
        if user_guess - game_state["secret_number"] > 20:
            hint = "📉 Way Too High! Much Lower!"
        return jsonify({
            "message": hint,
            "status": "high",
            "attempts_left": attempts_left
        })

if __name__ == "__main__":
    app.run(debug=True)