import os
import subprocess
import psycopg2
import psycopg2.extras
from psycopg2 import sql

# Conexão com o banco quando ele era local.
#HOST = "localhost"
#PORT = "5432"
#DB_NAME = "jogo_das_sílabas"
#USER = "postgres"
#PASSWORD = "postgres"

#def get_conn():
    #return psycopg2.connect(
        #host=HOST,
        #port=PORT,
        #dbname=DB_NAME,
        #user=USER,
        #password=PASSWORD
    #)

DATABASE_URL = "postgresql://neondb_owner:npg_Phc2rxpHna8A@ep-solitary-queen-ava9cl1a-pooler.c-11.us-east-1.aws.neon.tech/jogo-das-s%C3%ADlabas?sslmode=require&channel_binding=require"

def get_conn():
    return psycopg2.connect(DATABASE_URL)

def comando(comando):
    conn = get_conn()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    cur.execute(comando)

    resultado = cur.fetchall()

    cur.close()
    conn.close()

    return resultado

def pegar_palavras_nicho(id_nicho):
    return comando(f"SELECT * FROM palavras where id_nicho = {id_nicho}")

def pegar_palavra_por_id(id_nicho, var_index, var_id_palavra):
    return comando(f"SELECT * FROM palavras where id_nicho = {id_nicho} and id_palavra = {var_index + var_id_palavra};")