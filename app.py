from flask import Flask, render_template, request, redirect, jsonify
import json
import os
import random

app = Flask(__name__)
DATA_FILE = "data.json"

print(">>> CardFlow app loaded <<<")

# -------------------------------------------------
# Persistenz
# -------------------------------------------------

def load_data():
    if not os.path.exists(DATA_FILE):
        return {"sets": []}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# -------------------------------------------------
# Login (Mock)
# -------------------------------------------------

@app.route("/")
def login():
    return render_template("login.html")

# -------------------------------------------------
# Lernsets
# -------------------------------------------------

@app.route("/app")
def app_home():
    data = load_data()
    return render_template("learnsets.html", sets=data.get("sets", []))

@app.route("/create-set", methods=["POST"])
def create_set():
    name = request.form.get("name", "").strip()
    if not name:
        return redirect("/app")

    data = load_data()
    data["sets"].append({
        "name": name,
        "cards": []
    })
    save_data(data)
    return redirect("/app")

# -------------------------------------------------
# KF6 – Lernkarte erstellen
# -------------------------------------------------

@app.route("/add-card", methods=["POST"])
def add_card():
    set_name = request.form.get("set")
    title = request.form.get("title")
    body = request.form.get("body")
    answer = request.form.get("answer")

    data = load_data()
    for s in data["sets"]:
        if s["name"] == set_name:
            s["cards"].append({
                "title": title,
                "body": body,
                "answer": answer
            })
            break

    save_data(data)
    return redirect("/app")

# -------------------------------------------------
# QUIZ API (optional, kept for completeness)
# -------------------------------------------------

@app.route("/quiz", methods=["GET"])
def quiz_api():
    data = load_data()

    cards = []
    for s in data.get("sets", []):
        cards.extend(s.get("cards", []))

    if len(cards) < 2:
        return jsonify({"error": "Not enough cards for quiz"})

    question = random.choice(cards)
    correct = question["answer"]

    wrong = [c["answer"] for c in cards if c["answer"] != correct]
    random.shuffle(wrong)
    wrong = wrong[:3]

    answers = wrong + [correct]
    random.shuffle(answers)

    return jsonify({
        "title": question["title"],
        "body": question["body"],
        "answers": answers,
        "correct": correct
    })

@app.route("/quiz/answer", methods=["POST"])
def quiz_answer():
    data = request.json
    return jsonify({
        "correct": data.get("answer") == data.get("correct")
    })

# -------------------------------------------------
# GAMES / QUIZ PAGE (THIS POWERS games.html)
# -------------------------------------------------

@app.route("/games")
def games():
    data = load_data()

    # collect all cards
    cards = []
    for s in data.get("sets", []):
        cards.extend(s.get("cards", []))

    if len(cards) < 2:
        return render_template(
            "games.html",
            error="Create at least 2 cards to start a quiz."
        )

    # choose question
    question = random.choice(cards)
    correct_answer = question["answer"]

    # wrong answers ONLY from existing cards
    wrong_answers = [
        c["answer"] for c in cards
        if c["answer"] != correct_answer
    ]

    random.shuffle(wrong_answers)
    wrong_answers = wrong_answers[:3]

    options = wrong_answers + [correct_answer]
    random.shuffle(options)

    return render_template(
        "games.html",
        question=question,
        options=options
    )

@app.route("/games/answer", methods=["POST"])
def games_answer():
    selected = request.form.get("selected")
    correct = request.form.get("correct")

    return jsonify({
        "correct": selected == correct
    })

# -------------------------------------------------
# KI-Mock
# -------------------------------------------------

def ai_hint(card):
    return f"Think about the key concept of: {card['title']}"

@app.route("/ai-hint", methods=["POST"])
def ai_hint_api():
    card = request.json
    return jsonify({"hint": ai_hint(card)})

# -------------------------------------------------
# Start
# -------------------------------------------------

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
        use_reloader=False
    )
