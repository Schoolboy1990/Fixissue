from flask import Flask
app = Flask("")

@app.route("/")
def home():
    return "Bot is alive!"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
