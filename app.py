from flask import Flask, render_template, request, jsonify
from graph import run_agent
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    message = data.get("message")

    response = run_agent(message)

    return jsonify({"response": response})


if __name__ == "__main__":
    app.run(debug=True)