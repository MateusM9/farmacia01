import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime
from database.database import Database
from utils.ia_analise import IAAnalise
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import threading

class MainWindow:
    def __init__(self, user_id, nome_usuario, nivel_acesso):
        self.user_id = user_id
        self.nome_usuario = nome_usuario
        self.nivel_acesso = nivel_acesso
        self.db = Database()
        self.ia = IAAnalise()
        
        # Configurar janela principal
        self.janela = ctk.CTk()
        self.janela.title(f"Farmácia - Sistema de Estoque - Usuário: {nome_usuario}")
        self.janela.geometry("1400x800")
        
        # Configurar tema
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("green")
        
        self.criar_interface()
        self.atualizar_alertas()
        self.iniciar_atualizacao_automatica()
        
        self.janela.mainloop()
    
    def criar_interface(self):
        # Frame superior para alertas
        self.frame_alertas = ctk.CTkFrame(self.janela, fg_color="#2b2b2b", height=100)
        self.frame_alertas.pack(fill="x", padx=10, pady=5)
        
        self.label_alertas = ctk.CTkLabel(
            self.frame_alertas,
            text="Carregando alertas...",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.label_alertas.pack(pady=10)
        
        # Frame para botões principais
        frame_botoes = ctk.CTkFrame(self.janela)
        frame_botoes.pack(fill="x", padx=10, pady=5)
        
        botoes = [
            ("📦 Cadastrar Medicamento", self.cadastrar_medicamento),
            ("📋 Listar Medicamentos", self.listar_medicamentos),
            ("📊 Dashboard", self.mostrar_dashboard),
            ("📈 Relatórios IA", self.mostrar_relatorios_ia),
            ("👤 Gerenciar Usuários", self.gerenciar_usuarios if self.nivel_acesso == 'admin' else None),
            ("🔄 Movimentações", self.movimentacoes),
            ("📤 Sair", self.sair)
        ]
        
        for texto, comando in botoes:
            if comando:
                btn = ctk.CTkButton(frame_botoes, text=texto, command=comando)
                btn.pack(side="left", padx=5, pady=5)
        
        # Frame principal para conteúdo
        self.frame_conteudo = ctk.CTkFrame(self.janela)
        self.frame_conteudo.pack(fill="both", expand=True, padx=10, pady=5)
    
    def iniciar_atualizacao_automatica(self):
        def atualizar():
            self.atualizar_alertas()
            self.janela.after(300000, atualizar)  # Atualizar a cada 5 minutos
        
        self.janela.after(300000, atualizar)
    
    def atualizar_alertas(self):
        relatorio = self.ia.gerar_relatorio_completo()
        
        alertas_texto = "🔔 ALERTAS DO SISTEMA: "
        
        if relatorio['vencidos']:
            alertas_texto += f"⚠️ {len(relatorio['vencidos'])} medicamentos VENCIDOS! "
        
        if relatorio['vencendo']:
            alertas_texto += f"⏰ {len(relatorio['vencendo'])} medicamentos vão vencer "
        
        if relatorio['estoque_baixo']:
            alertas_texto += f"📦 {len(relatorio['estoque_baixo'])} medicamentos com estoque baixo "
        
        if relatorio['zerados']:
            alertas_texto += f"❌ {len(relatorio['zerados'])} medicamentos em falta "
        
        if relatorio['movimento_lento']:
            alertas_texto += f"🐢 {len(relatorio['movimento_lento'])} medicamentos com pouca saída "
        
        if relatorio['saida_acima_media']:
            alertas_texto += f"🔥 {len(relatorio['saida_acima_media'])} medicamentos com alta saída "
        
        if not any([relatorio['vencidos'], relatorio['vencendo'], relatorio['estoque_baixo'], 
                   relatorio['zerados'], relatorio['movimento_lento'], relatorio['saida_acima_media']]):
            alertas_texto += "✅ Todos os parâmetros estão normais"
        
        self.label_alertas.configure(text=alertas_texto)
        
        # Mudar cor com base na gravidade
        if relatorio['vencidos']:
            self.label_alertas.configure(text_color="red")
        elif relatorio['estoque_baixo'] or relatorio['zerados']:
            self.label_alertas.configure(text_color="orange")
        else:
            self.label_alertas.configure(text_color="green")
    
    def cadastrar_medicamento(self):
        # Limpar frame de conteúdo
        for widget in self.frame_conteudo.winfo_children():
            widget.destroy()
        
        # Criar formulário
        frame = ctk.CTkFrame(self.frame_conteudo)
        frame.pack(pady=20, padx=20, fill="both", expand=True)
        
        # Título
        titulo = ctk.CTkLabel(frame, text="Cadastrar Medicamento", font=ctk.CTkFont(size=24, weight="bold"))
        titulo.pack(pady=20)
        
        # Campos do formulário
        campos = [
            ("Código de Barras:", "entry_codigo"),
            ("Nome do Medicamento:", "entry_nome"),
            ("Princípio Ativo:", "entry_principio"),
            ("Fabricante:", "entry_fabricante"),
            ("Categoria:", "entry_categoria"),
            ("Quantidade Inicial:", "entry_quantidade"),
            ("Quantidade Mínima:", "entry_minima"),
            ("Preço de Compra (R$):", "entry_preco_compra"),
            ("Preço de Venda (R$):", "entry_preco_venda"),
            ("Data de Validade (AAAA-MM-DD):", "entry_validade"),
            ("Lote:", "entry_lote"),
            ("Localização na Farmácia:", "entry_localizacao")
        ]
        
        entries = {}
        
        for label_text, entry_name in campos:
            ctk.CTkLabel(frame, text=label_text).pack(pady=(10,0))
            entry = ctk.CTkEntry(frame, width=400)
            entry.pack(pady=(0,10))
            entries[entry_name] = entry
        
        def salvar():
            try:
                self.db.cursor.execute('''
                    INSERT INTO medicamentos (
                        codigo_barras, nome, principio_ativo, fabricante, categoria,
                        quantidade, quantidade_minima, preco_compra, preco_venda,
                        data_validade, lote, localizacao
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    entries['entry_codigo'].get(),
                    entries['entry_nome'].get(),
                    entries['entry_principio'].get(),
                    entries['entry_fabricante'].get(),
                    entries['entry_categoria'].get(),
                    int(entries['entry_quantidade'].get() or 0),
                    int(entries['entry_minima'].get() or 10),
                    float(entries['entry_preco_compra'].get() or 0),
                    float(entries['entry_preco_venda'].get() or 0),
                    entries['entry_validade'].get(),
                    entries['entry_lote'].get(),
                    entries['entry_localizacao'].get()
                ))
                
                self.db.conn.commit()
                messagebox.showinfo("Sucesso", "Medicamento cadastrado com sucesso!")
                
                # Limpar campos
                for entry in entries.values():
                    entry.delete(0, 'end')
                    
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao cadastrar: {str(e)}")
        
        btn_salvar = ctk.CTkButton(frame, text="Salvar Medicamento", command=salvar, height=40, width=200)
        btn_salvar.pack(pady=20)
    
    def listar_medicamentos(self):
        # Limpar frame de conteúdo
        for widget in self.frame_conteudo.winfo_children():
            widget.destroy()
        
        # Frame para filtros
        frame_filtros = ctk.CTkFrame(self.frame_conteudo)
        frame_filtros.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(frame_filtros, text="Filtrar por nome:").pack(side="left", padx=5)
        filtro_entry = ctk.CTkEntry(frame_filtros, width=200)
        filtro_entry.pack(side="left", padx=5)
        
        # Frame para a tabela
        frame_tabela = ctk.CTkFrame(self.frame_conteudo)
        frame_tabela.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Criar treeview
        colunas = ('ID', 'Código', 'Nome', 'Fabricante', 'Quantidade', 'Mínimo', 'Validade', 'Localização')
        tree = ttk.Treeview(frame_tabela, columns=colunas, show='headings', height=20)
        
        # Definir cabeçalhos
        for col in colunas:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        # Scrollbars
        scroll_y = ttk.Scrollbar(frame_tabela, orient="vertical", command=tree.yview)
        scroll_x = ttk.Scrollbar(frame_tabela, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        
        # Posicionar
        tree.grid(row=0, column=0, sticky='nsew')
        scroll_y.grid(row=0, column=1, sticky='ns')
        scroll_x.grid(row=1, column=0, sticky='ew')
        
        frame_tabela.grid_rowconfigure(0, weight=1)
        frame_tabela.grid_columnconfigure(0, weight=1)
        
        def carregar_dados():
            # Limpar tabela
            for item in tree.get_children():
                tree.delete(item)
            
            # Buscar dados
            filtro = filtro_entry.get()
            if filtro:
                self.db.cursor.execute('''
                    SELECT * FROM medicamentos WHERE nome LIKE ? ORDER BY nome
                ''', (f'%{filtro}%',))
            else:
                self.db.cursor.execute('SELECT * FROM medicamentos ORDER BY nome')
            
            medicamentos = self.db.cursor.fetchall()
            
            # Inserir dados
            for med in medicamentos:
                valores = (
                    med[0], med[1], med[2], med[4], 
                    med[6], med[7], med[11], med[13]
                )
                tree.insert('', 'end', values=valores)
        
        def aplicar_filtro(event=None):
            carregar_dados()
        
        filtro_entry.bind('<KeyRelease>', aplicar_filtro)
        
        # Botão para atualizar
        btn_atualizar = ctk.CTkButton(frame_filtros, text="Atualizar", command=carregar_dados)
        btn_atualizar.pack(side="left", padx=5)
        
        # Carregar dados inicial
        carregar_dados()
    
    def mostrar_dashboard(self):
        # Limpar frame de conteúdo
        for widget in self.frame_conteudo.winfo_children():
            widget.destroy()
        
        # Criar figura do matplotlib
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 8))
        
        # Gráfico 1: Medicamentos por categoria
        self.db.cursor.execute('''
            SELECT categoria, COUNT(*) as total 
            FROM medicamentos 
            GROUP BY categoria
        ''')
        dados = self.db.cursor.fetchall()
        
        if dados:
            categorias = [d[0] for d in dados]
            totais = [d[1] for d in dados]
            ax1.pie(totais, labels=categorias, autopct='%1.1f%%')
            ax1.set_title('Medicamentos por Categoria')
        
        # Gráfico 2: Alertas
        alertas = self.ia.gerar_relatorio_completo()
        tipos = ['Vencidos', 'Vencendo', 'Estoque Baixo', 'Zerados']
        quantidades = [
            len(alertas['vencidos']),
            len(alertas['vencendo']),
            len(alertas['estoque_baixo']),
            len(alertas['zerados'])
        ]
        
        cores = ['red', 'orange', 'yellow', 'gray']
        ax2.bar(tipos, quantidades, color=cores)
        ax2.set_title('Alertas do Sistema')
        ax2.set_ylabel('Quantidade')
        
        # Gráfico 3: Top medicamentos com mais saídas
        self.db.cursor.execute('''
            SELECT m.nome, SUM(mov.quantidade) as total
            FROM movimentacoes mov
            JOIN medicamentos m ON mov.medicamento_id = m.id
            WHERE mov.tipo = 'saida'
            GROUP BY m.nome
            ORDER BY total DESC
            LIMIT 10
        ''')
        dados = self.db.cursor.fetchall()
        
        if dados:
            nomes = [d[0][:15] + '...' if len(d[0]) > 15 else d[0] for d in dados]
            saidas = [d[1] for d in dados]
            ax3.barh(nomes, saidas)
            ax3.set_title('Top 10 Medicamentos Mais Vendidos')
        
        # Gráfico 4: Movimentações por mês
        self.db.cursor.execute('''
            SELECT strftime('%Y-%m', data_movimentacao) as mes,
                   SUM(CASE WHEN tipo = 'entrada' THEN quantidade ELSE 0 END) as entradas,
                   SUM(CASE WHEN tipo = 'saida' THEN quantidade ELSE 0 END) as saidas
            FROM movimentacoes
            GROUP BY mes
            ORDER BY mes DESC
            LIMIT 6
        ''')
        dados = self.db.cursor.fetchall()
        
        if dados:
            meses = [d[0] for d in dados]
            entradas = [d[1] or 0 for d in dados]
            saidas = [d[2] or 0 for d in dados]
            
            ax4.plot(meses, entradas, marker='o', label='Entradas')
            ax4.plot(meses, saidas, marker='s', label='Saídas')
            ax4.set_title('Movimentações por Mês')
            ax4.legend()
            ax4.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        
        # Embed no tkinter
        canvas = FigureCanvasTkAgg(fig, self.frame_conteudo)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
    
    def mostrar_relatorios_ia(self):
        # Limpar frame de conteúdo
        for widget in self.frame_conteudo.winfo_children():
            widget.destroy()
        
        # Título
        titulo = ctk.CTkLabel(
            self.frame_conteudo, 
            text="📊 Relatórios da IA - Análise Inteligente", 
            font=ctk.CTkFont(size=24, weight="bold")
        )
        titulo.pack(pady=20)
        
        # Frame para os relatórios
        frame_relatorios = ctk.CTkFrame(self.frame_conteudo)
        frame_relatorios.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Notebook para abas
        from tkinter import ttk
        notebook = ttk.Notebook(frame_relatorios)
        notebook.pack(fill="both", expand=True)
        
        # Aba 1: Alertas de Vencimento
        frame_vencimento = ttk.Frame(notebook)
        notebook.add(frame_vencimento, text="Vencimentos")
        self.mostrar_alertas_vencimento(frame_vencimento)
        
        # Aba 2: Estoque Baixo
        frame_estoque = ttk.Frame(notebook)
        notebook.add(frame_estoque, text="Estoque Baixo")
        self.mostrar_estoque_baixo(frame_estoque)
        
        # Aba 3: Movimentação Lenta
        frame_lento = ttk.Frame(notebook)
        notebook.add(frame_lento, text="Mov. Lenta")
        self.mostrar_movimento_lento(frame_lento)
        
        # Aba 4: Alta Demanda
        frame_alta = ttk.Frame(notebook)
        notebook.add(frame_alta, text="Alta Demanda")
        self.mostrar_alta_demanda(frame_alta)
        
        # Aba 5: Previsões
        frame_previsao = ttk.Frame(notebook)
        notebook.add(frame_previsao, text="Previsões")
        self.mostrar_previsoes(frame_previsao)
    
    def mostrar_alertas_vencimento(self, parent):
        # Treeview para vencimentos
        colunas = ('ID', 'Nome', 'Validade', 'Quantidade', 'Lote', 'Dias para Vencer')
        tree = ttk.Treeview(parent, columns=colunas, show='headings', height=15)
        
        for col in colunas:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        scroll_y = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll_y.set)
        
        tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")
        
        # Carregar dados
        vencendo = self.ia.verificar_vencimentos()
        vencidos = self.ia.verificar_medicamentos_vencidos()
        
        from datetime import datetime
        
        for med in vencendo:
            data_validade = datetime.strptime(med[2], '%Y-%m-%d')
            dias = (data_validade - datetime.now()).days
            tree.insert('', 'end', values=(med[0], med[1], med[2], med[3], med[4], f"{dias} dias"), tags=('vencendo',))
        
        for med in vencidos:
            tree.insert('', 'end', values=(med[0], med[1], med[2], med[3], med[4], "VENCIDO"), tags=('vencido',))
        
        # Colorir linhas
        tree.tag_configure('vencido', background='#ffcccc')
        tree.tag_configure('vencendo', background='#ffffcc')
    
    def mostrar_estoque_baixo(self, parent):
        colunas = ('ID', 'Nome', 'Quantidade', 'Mínimo', 'Diferença', 'Status')
        tree = ttk.Treeview(parent, columns=colunas, show='headings', height=15)
        
        for col in colunas:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        scroll_y = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll_y.set)
        
        tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")
        
        # Estoque baixo
        estoque_baixo = self.ia.verificar_estoque_baixo()
        zerados = self.ia.verificar_medicamentos_zerados()
        
        for med in estoque_baixo:
            diferenca = med[3] - med[2]
            tree.insert('', 'end', values=(med[0], med[1], med[2], med[3], diferenca, "BAIXO"), tags=('baixo',))
        
        for med in zerados:
            tree.insert('', 'end', values=(med[0], med[1], 0, med[2], med[2], "ZERADO"), tags=('zerado',))
        
        tree.tag_configure('zerado', background='#ffcccc')
        tree.tag_configure('baixo', background='#ffffcc')
    
    def mostrar_movimento_lento(self, parent):
        colunas = ('ID', 'Nome', 'Quantidade', 'Preço', 'Dias sem Movimento')
        tree = ttk.Treeview(parent, columns=colunas, show='headings', height=15)
        
        for col in colunas:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        scroll_y = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll_y.set)
        
        tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")
        
        # Movimento lento
        lento = self.ia.analisar_movimentacao_lenta()
        
        for med in lento:
            tree.insert('', 'end', values=med, tags=('lento',))
        
        tree.tag_configure('lento', background='#e6e6fa')
    
    def mostrar_alta_demanda(self, parent):
        colunas = ('ID', 'Nome', 'Saídas (30d)', 'Estoque Atual')
        tree = ttk.Treeview(parent, columns=colunas, show='headings', height=15)
        
        for col in colunas:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        scroll_y = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll_y.set)
        
        tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")
        
        # Alta demanda
        alta = self.ia.analisar_saida_acima_media()
        
        for med in alta:
            tree.insert('', 'end', values=med, tags=('alta',))
        
        tree.tag_configure('alta', background='#ffb6c1')
    
    def mostrar_previsoes(self, parent):
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(
            frame, 
            text="📈 Previsões de Reposição Necessária", 
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=10)
        
        colunas = ('Medicamento', 'Estoque Atual', 'Previsão (dias)', 'Motivo')
        tree = ttk.Treeview(frame, columns=colunas, show='headings', height=10)
        
        for col in colunas:
            tree.heading(col, text=col)
            tree.column(col, width=200)
        
        tree.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Previsões
        previsoes = self.ia.prever_necessidade_reposicao()
        
        for p in previsoes:
            tree.insert('', 'end', values=(
                p['medicamento'],
                p['estoque_atual'],
                p['previsao_dias'],
                p['motivo']
            ))
    
    def movimentacoes(self):
        # Janela de movimentações
        janela_mov = ctk.CTkToplevel(self.janela)
        janela_mov.title("Registrar Movimentação")
        janela_mov.geometry("500x400")
        
        # Buscar medicamentos
        self.db.cursor.execute("SELECT id, nome FROM medicamentos ORDER BY nome")
        medicamentos = self.db.cursor.fetchall()
        
        if not medicamentos:
            messagebox.showwarning("Aviso", "Nenhum medicamento cadastrado!")
            return
        
        medicamento_dict = {f"{m[1]} (ID: {m[0]})": m[0] for m in medicamentos}
        
        ctk.CTkLabel(janela_mov, text="Medicamento:").pack(pady=(20,5))
        combo_med = ctk.CTkComboBox(janela_mov, values=list(medicamento_dict.keys()), width=300)
        combo_med.pack()
        
        ctk.CTkLabel(janela_mov, text="Tipo de Movimentação:").pack(pady=(20,5))
        tipo_var = ctk.StringVar(value="entrada")
        
        frame_tipo = ctk.CTkFrame(janela_mov)
        frame_tipo.pack(pady=5)
        
        rb_entrada = ctk.CTkRadioButton(frame_tipo, text="Entrada", variable=tipo_var, value="entrada")
        rb_entrada.pack(side="left", padx=10)
        
        rb_saida = ctk.CTkRadioButton(frame_tipo, text="Saída", variable=tipo_var, value="saida")
        rb_saida.pack(side="left", padx=10)
        
        ctk.CTkLabel(janela_mov, text="Quantidade:").pack(pady=(20,5))
        entry_quantidade = ctk.CTkEntry(janela_mov, width=200)
        entry_quantidade.pack()
        
        ctk.CTkLabel(janela_mov, text="Observação:").pack(pady=(20,5))
        entry_obs = ctk.CTkEntry(janela_mov, width=300)
        entry_obs.pack()
        
        def registrar():
            try:
                medicamento_nome = combo_med.get()
                medicamento_id = medicamento_dict.get(medicamento_nome)
                tipo = tipo_var.get()
                quantidade = int(entry_quantidade.get())
                
                if not medicamento_id:
                    messagebox.showerror("Erro", "Selecione um medicamento!")
                    return
                
                # Registrar movimentação
                self.db.cursor.execute('''
                    INSERT INTO movimentacoes (medicamento_id, tipo, quantidade, usuario_id, observacao)
                    VALUES (?, ?, ?, ?, ?)
                ''', (medicamento_id, tipo, quantidade, self.user_id, entry_obs.get()))
                
                # Atualizar estoque
                if tipo == 'entrada':
                    self.db.cursor.execute('''
                        UPDATE medicamentos 
                        SET quantidade = quantidade + ? 
                        WHERE id = ?
                    ''', (quantidade, medicamento_id))
                else:
                    self.db.cursor.execute('''
                        UPDATE medicamentos 
                        SET quantidade = quantidade - ? 
                        WHERE id = ? AND quantidade >= ?
                    ''', (quantidade, medicamento_id, quantidade))
                
                self.db.conn.commit()
                messagebox.showinfo("Sucesso", "Movimentação registrada!")
                janela_mov.destroy()
                
                # Atualizar alertas
                self.atualizar_alertas()
                
            except ValueError:
                messagebox.showerror("Erro", "Quantidade inválida!")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao registrar: {str(e)}")
        
        btn_registrar = ctk.CTkButton(janela_mov, text="Registrar Movimentação", command=registrar, height=40, width=200)
        btn_registrar.pack(pady=30)
    
    def gerenciar_usuarios(self):
        # Janela de gerenciamento de usuários
        janela_users = ctk.CTkToplevel(self.janela)
        janela_users.title("Gerenciar Usuários")
        janela_users.geometry("600x500")
        
        # Frame para cadastro
        frame_cadastro = ctk.CTkFrame(janela_users)
        frame_cadastro.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(frame_cadastro, text="Cadastrar Novo Usuário", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)
        
        ctk.CTkLabel(frame_cadastro, text="Nome:").pack()
        entry_nome = ctk.CTkEntry(frame_cadastro, width=250)
        entry_nome.pack()
        
        ctk.CTkLabel(frame_cadastro, text="Usuário:").pack()
        entry_usuario = ctk.CTkEntry(frame_cadastro, width=250)
        entry_usuario.pack()
        
        ctk.CTkLabel(frame_cadastro, text="Senha:").pack()
        entry_senha = ctk.CTkEntry(frame_cadastro, show="*", width=250)
        entry_senha.pack()
        
        ctk.CTkLabel(frame_cadastro, text="Email:").pack()
        entry_email = ctk.CTkEntry(frame_cadastro, width=250)
        entry_email.pack()
        
        ctk.CTkLabel(frame_cadastro, text="Nível de Acesso:").pack()
        nivel_var = ctk.StringVar(value="usuario")
        combo_nivel = ctk.CTkComboBox(frame_cadastro, values=["admin", "usuario"], variable=nivel_var, width=250)
        combo_nivel.pack()
        
        def cadastrar_usuario():
            try:
                nome = entry_nome.get()
                usuario = entry_usuario.get()
                senha = entry_senha.get()
                email = entry_email.get()
                nivel = nivel_var.get()
                
                if not all([nome, usuario, senha]):
                    messagebox.showerror("Erro", "Preencha todos os campos obrigatórios!")
                    return
                
                # Hash da senha
                senha_hash = hashlib.sha256(senha.encode()).hexdigest()
                
                self.db.cursor.execute('''
                    INSERT INTO usuarios (nome, usuario, senha, email, nivel_acesso)
                    VALUES (?, ?, ?, ?, ?)
                ''', (nome, usuario, senha_hash, email, nivel))
                
                self.db.conn.commit()
                messagebox.showinfo("Sucesso", "Usuário cadastrado com sucesso!")
                
                # Limpar campos
                entry_nome.delete(0, 'end')
                entry_usuario.delete(0, 'end')
                entry_senha.delete(0, 'end')
                entry_email.delete(0, 'end')
                
                # Atualizar lista
                listar_usuarios()
                
            except sqlite3.IntegrityError:
                messagebox.showerror("Erro", "Nome de usuário já existe!")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao cadastrar: {str(e)}")
        
        btn_cadastrar = ctk.CTkButton(frame_cadastro, text="Cadastrar", command=cadastrar_usuario)
        btn_cadastrar.pack(pady=10)
        
        # Frame para listagem
        frame_lista = ctk.CTkFrame(janela_users)
        frame_lista.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(frame_lista, text="Usuários Cadastrados", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)
        
        colunas = ('ID', 'Nome', 'Usuário', 'Email', 'Nível', 'Data Cadastro')
        tree = ttk.Treeview(frame_lista, columns=colunas, show='headings', height=10)
        
        for col in colunas:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        scroll_y = ttk.Scrollbar(frame_lista, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll_y.set)
        
        tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")
        
        def listar_usuarios():
            for item in tree.get_children():
                tree.delete(item)
            
            self.db.cursor.execute('''
                SELECT id, nome, usuario, email, nivel_acesso, data_criacao 
                FROM usuarios
            ''')
            
            for usuario in self.db.cursor.fetchall():
                tree.insert('', 'end', values=usuario)
        
        listar_usuarios()
        
        def deletar_usuario():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Aviso", "Selecione um usuário!")
                return
            
            usuario_id = tree.item(selected[0])['values'][0]
            
            if usuario_id == self.user_id:
                messagebox.showerror("Erro", "Você não pode deletar seu próprio usuário!")
                return
            
            if messagebox.askyesno("Confirmar", "Tem certeza que deseja deletar este usuário?"):
                self.db.cursor.execute("DELETE FROM usuarios WHERE id = ?", (usuario_id,))
                self.db.conn.commit()
                listar_usuarios()
        
        btn_deletar = ctk.CTkButton(frame_lista, text="Deletar Usuário", command=deletar_usuario, fg_color="red")
        btn_deletar.pack(pady=10)
    
    def sair(self):
        if messagebox.askyesno("Sair", "Deseja realmente sair?"):
            self.db.fechar_conexao()
            self.ia.fechar_conexao()
            self.janela.quit()
            self.janela.destroy()