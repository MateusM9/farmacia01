from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from database.database import Database
from utils.ia_analise import IAAnalise
import hashlib
from datetime import datetime
import os

app = Flask(__name__, 
            template_folder='templates',
            static_folder='static')
app.secret_key = 'sua_chave_secreta_aqui_mude_isso'

db = Database()
ia = IAAnalise()

# Rota de Login
@app.route('/')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        usuario = request.form['usuario']
        senha = request.form['senha']
        
        resultado = db.verificar_login(usuario, senha)
        
        if resultado:
            session['user_id'] = resultado[0]
            session['user_nome'] = resultado[1]
            session['user_nivel'] = resultado[3]
            return redirect(url_for('dashboard'))  # REDIRECIONA PARA DASHBOARD
        else:
            return render_template('login.html', erro='Usuário ou senha inválidos')
    
    return render_template('login.html')

# Rota de Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# Dashboard Principal
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Buscar alertas da IA
    alertas = ia.gerar_relatorio_completo()
    
    # Estatísticas gerais
    cursor = db.get_cursor()
    cursor.execute("SELECT COUNT(*) FROM medicamentos")
    total_medicamentos = cursor.fetchone()[0]
    
    cursor.execute("SELECT SUM(quantidade) FROM medicamentos")
    total_itens = cursor.fetchone()[0] or 0
    
    cursor.execute("SELECT COUNT(*) FROM medicamentos WHERE quantidade <= quantidade_minima AND quantidade > 0")
    estoque_baixo = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM medicamentos WHERE quantidade = 0")
    zerados = cursor.fetchone()[0]
    
    return render_template('dashboard.html', 
                         nome=session['user_nome'],
                         nivel=session['user_nivel'],
                         alertas=alertas,
                         total_medicamentos=total_medicamentos,
                         total_itens=total_itens,
                         estoque_baixo=estoque_baixo,
                         zerados=zerados)

# Listar Medicamentos
@app.route('/medicamentos')
def medicamentos():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    cursor = db.get_cursor()
    cursor.execute('''
        SELECT id, codigo_barras, nome, fabricante, quantidade, 
               quantidade_minima, data_validade, localizacao
        FROM medicamentos 
        ORDER BY nome
    ''')
    medicamentos = cursor.fetchall()
    
    return render_template('medicamentos.html', 
                         medicamentos=medicamentos,
                         nome=session['user_nome'])

# API para buscar medicamentos (AJAX)
@app.route('/api/medicamentos')
def api_medicamentos():
    if 'user_id' not in session:
        return jsonify({'erro': 'Não autorizado'}), 401
    
    cursor = db.get_cursor()
    cursor.execute('SELECT id, nome, quantidade FROM medicamentos ORDER BY nome')
    medicamentos = cursor.fetchall()
    
    return jsonify([{'id': m[0], 'nome': m[1], 'quantidade': m[2]} for m in medicamentos])

# Cadastrar Medicamento
@app.route('/cadastrar', methods=['GET', 'POST'])
def cadastrar():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        try:
            cursor = db.get_cursor()
            cursor.execute('''
                INSERT INTO medicamentos (
                    codigo_barras, nome, principio_ativo, fabricante, categoria,
                    quantidade, quantidade_minima, preco_compra, preco_venda,
                    data_validade, lote, localizacao
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                request.form['codigo'],
                request.form['nome'],
                request.form['principio'],
                request.form['fabricante'],
                request.form['categoria'],
                int(request.form['quantidade']),
                int(request.form['minimo']),
                float(request.form['preco_compra']),
                float(request.form['preco_venda']),
                request.form['validade'],
                request.form['lote'],
                request.form['localizacao']
            ))
            
            db.get_connection().commit()
            return redirect(url_for('medicamentos'))
        except Exception as e:
            return render_template('cadastrar.html', erro=str(e), nome=session['user_nome'])
    
    return render_template('cadastrar.html', nome=session['user_nome'])

# Movimentações
@app.route('/movimentacoes', methods=['GET', 'POST'])
def movimentacoes():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        try:
            medicamento_id = request.form['medicamento_id']
            tipo = request.form['tipo']
            quantidade = int(request.form['quantidade'])
            observacao = request.form.get('observacao', '')
            
            cursor = db.get_cursor()
            # Registrar movimentação
            cursor.execute('''
                INSERT INTO movimentacoes (medicamento_id, tipo, quantidade, usuario_id, observacao)
                VALUES (?, ?, ?, ?, ?)
            ''', (medicamento_id, tipo, quantidade, session['user_id'], observacao))
            
            # Atualizar estoque
            if tipo == 'entrada':
                cursor.execute('''
                    UPDATE medicamentos 
                    SET quantidade = quantidade + ? 
                    WHERE id = ?
                ''', (quantidade, medicamento_id))
            else:
                cursor.execute('''
                    UPDATE medicamentos 
                    SET quantidade = quantidade - ? 
                    WHERE id = ? AND quantidade >= ?
                ''', (quantidade, medicamento_id, quantidade))
            
            db.get_connection().commit()
            return jsonify({'sucesso': True})
            
        except Exception as e:
            return jsonify({'erro': str(e)}), 400
    
    # Buscar últimas movimentações
    cursor = db.get_cursor()
    cursor.execute('''
        SELECT m.nome, mov.tipo, mov.quantidade, mov.data_movimentacao, u.nome
        FROM movimentacoes mov
        JOIN medicamentos m ON mov.medicamento_id = m.id
        JOIN usuarios u ON mov.usuario_id = u.id
        ORDER BY mov.data_movimentacao DESC
        LIMIT 50
    ''')
    movimentacoes = cursor.fetchall()
    
    return render_template('movimentacoes.html', 
                         movimentacoes=movimentacoes,
                         nome=session['user_nome'])

# Relatórios da IA
@app.route('/relatorios')
def relatorios():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    alertas = ia.gerar_relatorio_completo()
    
    return render_template('relatorios.html', 
                         alertas=alertas,
                         nome=session['user_nome'])

# API para dados do dashboard (gráficos)
@app.route('/api/dashboard/dados')
def api_dashboard():
    if 'user_id' not in session:
        return jsonify({'erro': 'Não autorizado'}), 401
    
    cursor = db.get_cursor()
    # Dados para gráficos
    cursor.execute('''
        SELECT categoria, COUNT(*) as total 
        FROM medicamentos 
        GROUP BY categoria
    ''')
    categorias = cursor.fetchall()
    
    cursor.execute('''
        SELECT strftime('%Y-%m', data_movimentacao) as mes,
               SUM(CASE WHEN tipo = 'entrada' THEN quantidade ELSE 0 END) as entradas,
               SUM(CASE WHEN tipo = 'saida' THEN quantidade ELSE 0 END) as saidas
        FROM movimentacoes
        GROUP BY mes
        ORDER BY mes DESC
        LIMIT 6
    ''')
    movimentos = cursor.fetchall()
    
    return jsonify({
        'categorias': [{'nome': c[0], 'total': c[1]} for c in categorias],
        'movimentos': [{'mes': m[0], 'entradas': m[1] or 0, 'saidas': m[2] or 0} for m in movimentos]
    })

@app.teardown_appcontext
def close_database(error):
    """Fecha a conexão com o banco de dados após cada requisição"""
    db.fechar_conexao()
    ia.fechar_conexao()

if __name__ == '__main__':
    app.run(debug=True)