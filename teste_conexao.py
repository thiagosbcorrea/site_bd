import yaml
import pymysql

with open("config.yaml") as f:
    cfg = yaml.safe_load(f)


"""
A conexão é estabelecida usando a biblioteca pymysql, que permite interagir com bancos de dados MySQL em Python.
conn é a conexão com o banco de dados MySQL usando as configurações fornecidas no arquivo config.yaml. 
(que são ocultadas por motivos de segurança).
cursor é um objeto que permite executar comandos SQL no banco de dados.

"""
conn = pymysql.connect(
    host=cfg["host"], port=cfg["port"],
    user=cfg["user"], password=cfg["password"],
    database=cfg["database"],
    cursorclass=pymysql.cursors.DictCursor,
)

with conn.cursor() as cursor:
    cursor.execute("SHOW TABLES")
    print(cursor.fetchall())

conn.close()