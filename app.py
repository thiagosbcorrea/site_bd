import yaml
import pymysql
from flask import Flask, render_template, request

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

	sql = """
		SELECT
		    f.n_tombamento,
		    f.estado_conservacao,
		    i.situacao_identificacao,
		    i.determinador,
		    i.ano_determinacao,
		    c.data_coleta,
		    l.municipio,
		    l.localidade,
		    cg.unidade,
		    cg.idade_geologica,
		    COUNT(*) OVER() AS total_resultados
		FROM fossil AS f
		INNER JOIN identificacao_taxonomica AS i
		    ON i.id_identificacao = f.fk_Identificacao_Taxonomica_id_identificacao
		INNER JOIN coleta AS c
		    ON c.id_coleta = f.fk_Coleta_id_coleta
		INNER JOIN localizacao AS l
		    ON l.id_localizacao = c.fk_Localizacao_id_localizacao
		INNER JOIN contexto_geologico AS cg
		    ON cg.id_contexto = c.fk_Contexto_Geologico_id_contexto
		ORDER BY f.n_tombamento
	"""
	conn = get_connection()

	with conn.cursor() as cursor:
		cursor.execute(sql)
		fosseis = cursor.fetchall()
	
	conn.close()

	#pega primeiro valor da primeira linha retornada em fosseis
	total_resultados = (
		fosseis[0]["total_resultados"] if fosseis else 0)

	return render_template(
		"inicio.html", fosseis=fosseis, total_resultados=total_resultados
	)


@app.route("/mapa")
def mapa():
    return render_template("mapa.html")
    
@app.route("/taxonomia")
def taxonomia():
	sql = """
		SELECT
	    	i.id_identificacao,
	    	i.determinador,
	    	i.ano_determinacao,
	    	i.situacao_identificacao,
	    	COUNT(DISTINCT f.n_tombamento) AS total_fosseis,
	    	t.nome_taxon,
	    	t.categoria,
	    	COUNT(*) OVER() AS total_resultados
		FROM identificacao_taxonomica AS i
		LEFT JOIN fossil AS f
    		ON f.fk_Identificacao_Taxonomica_id_identificacao = i.id_identificacao
		LEFT JOIN ecomposta AS ec
    		ON ec.fk_Identificacao_Taxonomica_id_identificacao = i.id_identificacao
		LEFT JOIN taxon AS t
    		ON t.id_taxon = ec.fk_Taxon_id_taxon
		GROUP BY
    		i.id_identificacao,
		    i.determinador,
		    i.ano_determinacao,
		    i.situacao_identificacao,
		    t.id_taxon,
		    t.nome_taxon,
		    t.categoria
		ORDER BY
		    (t.id_taxon IS NULL) DESC,
		    i.id_identificacao,
		    t.categoria,
		    t.nome_taxon
	"""

	conn = get_connection()

	with conn.cursor() as cursor:
		cursor.execute(sql)
		resultados = cursor.fetchall()

	conn.close()

	#lista de ids sem repeticao
	ids = sorted(set(linha["id_identificacao"] for linha in resultados))

	#pega id selecionado no forms e passa pra int
	id_selecionado = request.args.get("id", type=int)

	if id_selecionado not in ids:
		id_selecionado = ids[0] if ids else None

	#mostra so a id escolhida
	linhas = [
		linha for linha in resultados
		if linha["id_identificacao"] == id_selecionado
	]

	#pega as categorias sem repeticao
	categorias = list(dict.fromkeys(
		linha["categoria"]
		for linha in linhas 
		if linha["categoria"] is not None
	))

	return render_template("taxonomia.html", ids=ids, 
		id_selecionado=id_selecionado, linhas=linhas, categorias=categorias
		)



		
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


