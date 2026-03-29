import sqlite3
import hashlib
from datetime import datetime
import os
import threading

local = threading.local()

class Database:
    def __init__(self):
        # Criar diretório database se não existir
        if not os.path.exists('database'):
            os.makedirs('database')
        
        self.criar_tabelas()
        self.criar_admin_padrao()
    
    def get_connection(self):
        """Obtém uma conexão para a thread atual"""
        if not hasattr(local, 'conn'):
            local.conn = sqlite3.connect('database/farmacia.db', check_same_thread=False)
            local.conn.row_factory = sqlite3.Row
        return local.conn
    
    def get_cursor(self):
        """Obtém um cursor para a thread atual"""
        conn = self.get_connection()
        return conn.cursor()
    
    def criar_tabelas(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Tabela de usuários
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                usuario TEXT UNIQUE NOT NULL,
                senha TEXT NOT NULL,
                email TEXT,
                nivel_acesso TEXT DEFAULT 'usuario',
                data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabela de medicamentos (informações gerais)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS medicamentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo_barras TEXT UNIQUE,
                nome TEXT NOT NULL,
                principio_ativo TEXT,
                fabricante TEXT,
                categoria TEXT,
                preco_compra REAL,
                preco_venda REAL,
                localizacao TEXT,
                data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # NOVA TABELA: Lotes (um medicamento pode ter vários lotes)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS lotes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                medicamento_id INTEGER NOT NULL,
                lote TEXT NOT NULL,
                quantidade INTEGER DEFAULT 0,
                quantidade_minima INTEGER DEFAULT 10,
                data_validade DATE NOT NULL,
                data_entrada DATE DEFAULT CURRENT_DATE,
                preco_compra REAL,
                preco_venda REAL,
                FOREIGN KEY (medicamento_id) REFERENCES medicamentos (id) ON DELETE CASCADE,
                UNIQUE(medicamento_id, lote)
            )
        ''')
        
        # Tabela de movimentações (agora referenciando o lote)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS movimentacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lote_id INTEGER NOT NULL,
                medicamento_id INTEGER NOT NULL,
                tipo TEXT CHECK(tipo IN ('entrada', 'saida')),
                quantidade INTEGER NOT NULL,
                data_movimentacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                usuario_id INTEGER,
                observacao TEXT,
                FOREIGN KEY (lote_id) REFERENCES lotes (id),
                FOREIGN KEY (medicamento_id) REFERENCES medicamentos (id),
                FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
            )
        ''')
        
        conn.commit()
        print("Tabelas criadas com sucesso!")
    
    def criar_admin_padrao(self):
        cursor = self.get_cursor()
        cursor.execute("SELECT * FROM usuarios WHERE usuario = 'admin'")
        if not cursor.fetchone():
            senha_hash = hashlib.sha256('admin123'.encode()).hexdigest()
            cursor.execute('''
                INSERT INTO usuarios (nome, usuario, senha, nivel_acesso)
                VALUES (?, ?, ?, ?)
            ''', ('Administrador', 'admin', senha_hash, 'admin'))
            self.get_connection().commit()
            print("Usuário admin criado com sucesso!")
    
    def verificar_login(self, usuario, senha):
        senha_hash = hashlib.sha256(senha.encode()).hexdigest()
        cursor = self.get_cursor()
        cursor.execute('''
            SELECT id, nome, usuario, nivel_acesso 
            FROM usuarios 
            WHERE usuario = ? AND senha = ?
        ''', (usuario, senha_hash))
        return cursor.fetchone()
    
    def fechar_conexao(self):
        if hasattr(local, 'conn'):
            local.conn.close()
            del local.conn