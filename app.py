import yaml
import pymysql
import folium
import json
from pathlib import Path
from flask import Flask, render_template, request
from branca.element import Element
from branca.element import MacroElement
from jinja2 import Template

app = Flask(__name__)

with (Path(__file__).resolve().parent / "config.yaml").open(encoding="utf-8") as f:
    cfg = yaml.safe_load(f)

def get_connection():
    return pymysql.connect(
        host=cfg["host"],
        port=cfg["port"],
        user=cfg["user"],
        password=cfg["password"],
        database=cfg["database"],
        charset="utf8mb4",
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

    # Consulta ao banco de dados
    sql = """
        SELECT
            c.id_coleta,
            c.data_coleta,
            c.latitude,
            c.longitude,
            co.nome_completo AS coletor,
            l.municipio,
            l.localidade,
            COUNT(*) OVER() AS total_resultados
        FROM realiza AS r
        INNER JOIN coletor AS co
            ON co.id_coletor = r.fk_Coletor_id_coletor
        INNER JOIN coleta AS c
            ON c.id_coleta = r.fk_Coleta_id_coleta
        INNER JOIN localizacao AS l
            ON l.id_localizacao = c.fk_Localizacao_id_localizacao
        ORDER BY c.id_coleta, co.nome_completo
    """

    conn = get_connection()

    with conn.cursor() as cursor:
        cursor.execute(sql)
        resultados = cursor.fetchall()

    conn.close()

    # Agrupando linhas por municipio e coleta
    municipios = {}

    for linha in resultados:

        nome_municipio = linha["municipio"] or "Não informado"

        if nome_municipio not in municipios:
            municipios[nome_municipio] = {
                "municipio": nome_municipio,
                "coletas": {}
            }

        coletas_municipio = municipios[nome_municipio]["coletas"]

        id_coleta = linha["id_coleta"]

        if id_coleta not in coletas_municipio:
            coletas_municipio[id_coleta] = {
                "id_coleta": id_coleta,
                "data_coleta": linha["data_coleta"],
                "localidade": linha["localidade"],
                "coletores": [],
                "latitude": linha["latitude"],
                "longitude": linha["longitude"]
            }

        coletas_municipio[id_coleta]["coletores"].append(
            linha["coletor"]
        )

    # Convertendo o agrupamento em lista
    municipios_lista = []

    for nome, dados in municipios.items():

        coletas_municipio = list(dados["coletas"].values())

        coordenadas = [
            (float(coleta["latitude"]), float(coleta["longitude"]))
            for coleta in coletas_municipio
            if coleta["latitude"] is not None
            and coleta["longitude"] is not None
        ]

        if coordenadas:

            latitude_media = sum(
                ponto[0] for ponto in coordenadas
            ) / len(coordenadas)

            longitude_media = sum(
                ponto[1] for ponto in coordenadas
            ) / len(coordenadas)

        else:
            latitude_media = None
            longitude_media = None

        municipios_lista.append({
            "municipio": nome,
            "coletas": coletas_municipio,
            "latitude": latitude_media,
            "longitude": longitude_media
        })

    # Municipios com coordenadas
    municipios_mapa = [
        municipio for municipio in municipios_lista
        if municipio["latitude"] is not None
        and municipio["longitude"] is not None
    ]

    # Criando o mapa
    mapa = folium.Map(
        location=[-7.2, -39.5],
        zoom_start=6
    )

    # Criando os marcadores
    for municipio in municipios_mapa:

        marcador = folium.Marker(
            location=[
                municipio["latitude"],
                municipio["longitude"]
            ],
            tooltip=municipio["municipio"],
            icon=folium.Icon(
                color="orange",
                icon="info-sign"
            )
        )

        marcador.add_to(mapa)

        # Associando o clique ao marcador
        codigo = json.dumps(municipio["municipio"])

        script = MacroElement()

        script._template = Template("""
            {% macro script(this, kwargs) %}
                {{ this.marker_name }}.on('click', function(e) {
                    console.log("Marcador clicado:", {{ this.codigo }});

                    window.parent.postMessage(
                        {municipio: {{ this.codigo }}},
                        '*'
                    );
                });
            {% endmacro %}
        """)

        script.marker_name = marcador.get_name()
        script.codigo = codigo

        mapa.add_child(script)

    # Ajustando o enquadramento
    if municipios_mapa:

        pontos = [
            [municipio["latitude"], municipio["longitude"]]
            for municipio in municipios_mapa
        ]

        mapa.fit_bounds(pontos)

    # Salvando o mapa
    mapa.save("static/coletores_mapa.html")

    return render_template(
        "mapa.html",
        municipios=municipios_lista,
        municipios_mapa=municipios_mapa
    )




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



        
    
@app.route("/tempo")
def tempo():
    with get_connection() as conn:
        with conn.cursor() as cursor:
            sql = """
                SELECT
                    cg.unidade,
                    cg.idade_geologica,
                    COUNT(DISTINCT f.n_tombamento) AS total_fosseis,
                    COUNT(DISTINCT c.id_coleta) AS total_coletas,
                    COALESCE(SUM(f.n_pecas), 0) AS total_pecas
                FROM contexto_geologico AS cg
                INNER JOIN coleta AS c
                    ON c.fk_Contexto_Geologico_id_contexto = cg.id_contexto
                INNER JOIN fossil AS f
                    ON f.fk_Coleta_id_coleta = c.id_coleta
                GROUP BY
                    cg.id_contexto,
                    cg.unidade,
                    cg.idade_geologica
                ORDER BY total_fosseis DESC;
            """

            cursor.execute(sql)
            resultados = cursor.fetchall()

    return render_template("tempo.html", resultados=resultados)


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


