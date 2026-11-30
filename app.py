import yaml
import pymysql
from flask import Flask, render_template

app = Flask(__name__)

with open("config.yaml") as f:
    cfg = yaml.safe_load(f)

def get_connection():
    return pymysql.connect(
        host=cfg["host"], port=cfg["port"],
        user=cfg["user"], password=cfg["password"],
        database=cfg["database"],
        cursorclass=pymysql.cursors.DictCursor,
    )

@app.route("/")

def inicio():
    return render_template("inicio.html")
@app.route("/mapa")
def mapa():
    return render_template("mapa.html")
@app.route("/taxonomia")
def taxonomia():
    return render_template("taxonomia.html")
@app.route("/tempo")
def tempo():
    return render_template("tempo.html")
@app.route("/conservacao")
def conservacao():
    return render_template("conservacao.html")
@app.route("/maiores")
def maiores():
    return render_template("maiores.html")
@app.route("/ranking")
def ranking():
    return render_template("ranking.html")


if __name__ == "__main__":
    app.run(debug=True)


