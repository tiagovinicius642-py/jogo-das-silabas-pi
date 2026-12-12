from flask import Flask, render_template, request, jsonify, session, url_for, redirect
import random
import model
import os
from datetime import timedelta

flask = Flask(__name__)
# Em produção, use uma variável de ambiente; para testes locais, pode usar uma string fixa
flask.secret_key = os.environ.get("SECRET_KEY", "uma-chave-secreta-fixa-para-dev")

flask.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=3650)
flask.config['SESSION_COOKIE_HTTPONLY'] = True
flask.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

@flask.before_request
def inicializar_progresso():
  
  session.permanent = True

  if "progresso" not in session:
    session["progresso"] = {
        "frutas": 0,
        "animais": 0,
        "cores": 0,
        "universo": 0,
    }
    session.modified = True

@flask.route('/')
def home():
    return render_template('home.html')

@flask.route('/temas')
def temas():
    return render_template('temas.html')

@flask.route('/proxima')
def proxima():

    nicho = session.get('ultimo_nicho', 1)

    return redirect(
        url_for(
            'mostrar_nicho',
            num=nicho
        )
    )

@flask.route('/acerto')
def acerto():

    return render_template(
        'acerto.html',
        formedWord=session.get('ultima_palavra', ''),
        num=session.get('ultimo_nicho')
    )

@flask.route('/erro')
def erro():

    return render_template(
        'erro.html',
        num=session.get('ultimo_nicho')
    )

@flask.route('/nicho_completo/<int:num>')
def nicho_completo(num):

    nomes = {
        1: 'Frutas',
        2: 'Animais',
        3: 'Cores',
        4: 'Universo'
    }

    return render_template(
        'nicho_completo.html',
        nome_nicho=nomes[num],
        num=num
    )

@flask.route('/puzzle_completo', methods=['POST'])
def puzzle_completo():

    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Nenhum dado recebido"
        }), 400

    puzzle = int(data.get('puzzle', 0))
    nicho = int(data.get('nicho', 0))
    formedWord = data.get('palavra')

    session['puzzle'] = puzzle
    session['ultimo_nicho'] = nicho
    session['ultima_palavra'] = formedWord

    mapa = {
        1: 'frutas',
        2: 'animais',
        3: 'cores',
        4: 'universo'
    }

    session['progresso'][mapa[nicho]] += 1
    session.modified = True

    limites = {
        1: 25,  # frutas
        2: 25,  # animais
        3: 25,  # cores
        4: 50   # universo
    }

    if session['progresso'][mapa[nicho]] >= limites[nicho]:

        return jsonify({
            "success": True,
            "redirect": f"/nicho_completo/{nicho}"
        }), 200

    return jsonify({
        "success": True,
        "redirect": "/acerto"
    }), 200

@flask.route('/puzzle_errado', methods=['POST'])
def puzzle_errado():

    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Nenhum dado recebido"
        }), 400
    
    nicho = int(data.get('nicho', 0))
    session['ultimo_nicho'] = nicho
    session.modified = True

    return jsonify({
        "success": True,
        "redirect": "/erro"
    }), 200

@flask.route('/reiniciar_nicho/<int:num>')
def reiniciar_nicho(num):

    mapa = {
        1: 'frutas',
        2: 'animais',
        3: 'cores',
        4: 'universo'
    }

    session['progresso'][mapa[num]] = 0
    session.modified = True

    return redirect(
        url_for(
            'mostrar_nicho',
            num=str(num)
        )
    )

@flask.route('/nicho/<string:num>')
def mostrar_nicho(num):

    var = 0
    id_palavra = 0
    var_fundo = ""
    

    if num == '1':
        var = 644
        id_palavra = session['progresso']['frutas']
        var_fundo = url_for('static', filename='uploads/Tela_frutas.png')

    elif num == '2':
        var = 669
        id_palavra = session['progresso']['animais']
        var_fundo = url_for('static', filename='uploads/Tela_animais.png')

    elif num == '3':
        var = 694
        id_palavra = session['progresso']['cores']
        var_fundo = url_for('static', filename='uploads/Tela_cores2.png')

    elif num == '4':
        var = 719
        id_palavra = session['progresso']['universo']
        var_fundo = url_for('static', filename='uploads/Tela_universo2.png')

    id_nicho = int(num)

    resultado = model.pegar_palavra_por_id(
        id_nicho,
        var,
        id_palavra
    )

    if not resultado:

        return redirect(
            url_for(
                'nicho_completo',
                num=id_nicho
            )
        )

    palavra = resultado[0]

    var_palavra = palavra['palavra']
    var_palavra2 = palavra['palavra'].lower()
    var_cor = palavra['cor']
    lista_imagens = []

    for i in range(id_palavra, id_palavra + 4):
        try:
            objeto = model.pegar_palavra_por_id(id_nicho, var, i)[0]
            var_imagem = objeto['img']
            lista_imagens.append(var_imagem)

        except IndexError:
            lista_imagens.append('/static/uploads/vazio.png')

    var_imagem = lista_imagens[0]

    silabas_específicas = []

    for silaba in palavra['silaba'].split('&'):
        silabas_específicas.append(
            (silaba, palavra['cor'])
        )

    todas_palavras = model.pegar_palavras_nicho(id_nicho)

    silabas_aleatórias = []

    for item in todas_palavras:

        if item['id_palavra'] != palavra['id_palavra']:

            for silaba in item['silaba'].split('&'):

                silabas_aleatórias.append(
                    (silaba, item['cor'])
                )

    while len(silabas_aleatórias) + len(silabas_específicas) > 9:

        silabas_aleatórias.pop(
            random.randrange(len(silabas_aleatórias))
        )

    silabas = silabas_aleatórias + silabas_específicas

    random.shuffle(silabas)

    puzzle_id = palavra['id_palavra']

    return render_template(
        'level.html',
        silabas=silabas,
        silabas_específicas=silabas_específicas,
        var_imagem=var_imagem,
        var_fundo=var_fundo,
        var_palavra=var_palavra,
        var_palavra2=var_palavra2,
        var_cor=var_cor,
        puzzle_id=puzzle_id,
        id_nicho=id_nicho,
        lista_imagens=lista_imagens
    )

@flask.route('/progresso')
def progresso():
    return render_template('progresso.html')

@flask.route('/principal')
def principal():
    return render_template('principal.html')

def run():
    port = int(os.environ.get("PORT", 10000))
    flask.run(host="0.0.0.0", port=port, debug=False)

if __name__ == "__main__":
    run()
