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

    sql = """
        SELECT
            COALESCE(estado_conservacao, 'Não informado') AS estado_conservacao,
            COUNT(*) AS total_fosseis,
            ROUND(AVG(n_pecas), 2) AS media_pecas,
            SUM(COALESCE(n_especimes, 0)) AS total_especimes 
            FROM fossil
        GROUP BY COALESCE(estado_conservacao, 'Não informado')
        ORDER BY total_fosseis DESC
    """
    conn = get_connection()
    with conn.cursor() as cursor:
        cursor.execute(sql)
        linhas = cursor.fetchall()
    conn.close()

    totais = {linha["estado_conservacao"]: linha["total_fosseis"] for linha in linhas}
    return render_template("conservacao.html", totais=totais)
    return render_template("conservacao.html")
@app.route("/maiores")
def maiores():
    sql = """
        SELECT
            c.id_coleta,
            c.data_coleta,
            COUNT(f.n_tombamento) AS total_fosseis,
            COUNT(*) OVER() AS total_coletas_acima_media
        FROM coleta AS c
        INNER JOIN fossil AS f
            ON f.fk_Coleta_id_coleta = c.id_coleta
        GROUP BY c.id_coleta, c.data_coleta
        HAVING COUNT(f.n_tombamento) > (
            SELECT AVG(resumo.qtd_fosseis)
            FROM (
                SELECT COUNT(*) AS qtd_fosseis
                FROM fossil
                GROUP BY fk_Coleta_id_coleta
            ) AS resumo
        )
        ORDER BY total_fosseis DESC, c.id_coleta
    """   

    conn = get_connection()
    with conn.cursor() as cursor:
        cursor.execute(sql)
        coletas = cursor.fetchall()
    conn.close()
    
    return render_template("maiores.html", coletas=coletas)



if __name__ == "__main__":
    app.run(debug=True)


