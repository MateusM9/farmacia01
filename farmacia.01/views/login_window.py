import sys
import os
# Adicionar o diretório pai ao path para encontrar o módulo database
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import customtkinter as ctk
from tkinter import messagebox
import hashlib
from database.database import Database

class LoginWindow:
    def __init__(self):
        self.db = Database()
        
        # Configurar janela
        self.janela = ctk.CTk()
        self.janela.title("Farmácia - Sistema de Estoque")
        self.janela.geometry("400x500")
        self.janela.resizable(False, False)
        
        # Centralizar janela
        self.janela.update_idletasks()
        largura = self.janela.winfo_width()
        altura = self.janela.winfo_height()
        x = (self.janela.winfo_screenwidth() // 2) - (largura // 2)
        y = (self.janela.winfo_screenheight() // 2) - (altura // 2)
        self.janela.geometry(f'{largura}x{altura}+{x}+{y}')
        
        self.criar_interface()
    
    def criar_interface(self):
        # Frame principal
        main_frame = ctk.CTkFrame(self.janela, corner_radius=20)
        main_frame.pack(pady=50, padx=40, fill="both", expand=True)
        
        # Título
        titulo = ctk.CTkLabel(
            main_frame, 
            text="Farmácia\nSistema de Estoque", 
            font=ctk.CTkFont(size=28, weight="bold")
        )
        titulo.pack(pady=30)
        
        # Subtítulo
        subtitulo = ctk.CTkLabel(
            main_frame, 
            text="Faça login para continuar",
            font=ctk.CTkFont(size=14)
        )
        subtitulo.pack(pady=10)
        
        # Campo usuário
        self.usuario_entry = ctk.CTkEntry(
            main_frame, 
            placeholder_text="Usuário",
            width=250,
            height=35
        )
        self.usuario_entry.pack(pady=10)
        
        # Campo senha
        self.senha_entry = ctk.CTkEntry(
            main_frame, 
            placeholder_text="Senha",
            show="*",
            width=250,
            height=35
        )
        self.senha_entry.pack(pady=10)
        
        # Botão login
        btn_login = ctk.CTkButton(
            main_frame,
            text="Entrar",
            width=250,
            height=40,
            command=self.fazer_login,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        btn_login.pack(pady=20)
        
        # Informação de demonstração
        info_text = ctk.CTkLabel(
            main_frame,
            text="Usuário: admin\nSenha: admin123",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        info_text.pack(pady=10)
        
        # Bind da tecla Enter
        self.janela.bind('<Return>', lambda event: self.fazer_login())
    
    def fazer_login(self):
        usuario = self.usuario_entry.get()
        senha = self.senha_entry.get()
        
        if not usuario or not senha:
            messagebox.showerror("Erro", "Preencha todos os campos!")
            return
        
        resultado = self.db.verificar_login(usuario, senha)
        
        if resultado:
            user_id, nome, usuario, nivel = resultado
            messagebox.showinfo("Sucesso", f"Bem-vindo, {nome}!")
            self.janela.destroy()
            
            # Abrir janela principal
            from views.main_window import MainWindow
            MainWindow(user_id, nome, nivel)
        else:
            messagebox.showerror("Erro", "Usuário ou senha incorretos!")
    
    def iniciar(self):
        self.janela.mainloop()