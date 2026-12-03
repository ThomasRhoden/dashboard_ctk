import sqlite3
import customtkinter as ctk
from tkinter import ttk, messagebox

# ==========================================
# CONFIGURACAO
# ==========================================
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

DB_NAME = "dashboard_crud.db"


# ==========================================
# BANCO DE DADOS + DADOS INICIAIS
# ==========================================
class Database:
    def __init__(self, db_name=DB_NAME):
        self.conn = sqlite3.connect(db_name)
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.create_tables()
        self.seed_data()

    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                telefone TEXT
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS produtos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                categoria TEXT,
                preco REAL NOT NULL,
                estoque INTEGER NOT NULL DEFAULT 0
            )
        """)
        self.conn.commit()

    def seed_data(self):
        usuarios = [
            ("Ana Souza", "ana@email.com", "(51) 99911-1001"),
            ("Bruno Lima", "bruno@email.com", "(51) 99911-1002"),
            ("Carla Mendes", "carla@email.com", "(51) 99911-1003"),
            ("Daniel Rocha", "daniel@email.com", "(51) 99911-1004"),
            ("Eduarda Alves", "eduarda@email.com", "(51) 99911-1005"),
            ("Felipe Costa", "felipe@email.com", "(51) 99911-1006"),
            ("Gabriela Martins", "gabriela@email.com", "(51) 99911-1007"),
            ("Henrique Silva", "henrique@email.com", "(51) 99911-1008"),
            ("Isabela Freitas", "isabela@email.com", "(51) 99911-1009"),
            ("João Pereira", "joao@email.com", "(51) 99911-1010"),
        ]

        produtos = [
            ("Teclado USB", "Informática", 89.90, 20),
            ("Mouse óptico", "Informática", 49.90, 35),
            ("Monitor 24 polegadas", "Informática", 799.00, 8),
            ("Caderno universitário", "Papelaria", 24.50, 50),
            ("Caneta azul", "Papelaria", 2.50, 200),
            ("Mochila", "Acessórios", 139.90, 15),
            ("Headset", "Informática", 159.90, 12),
            ("Webcam HD", "Informática", 119.00, 10),
            ("Garrafa térmica", "Utilidades", 59.90, 18),
            ("Cabo USB-C", "Acessórios", 29.90, 40),
        ]

        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM usuarios")
        if cursor.fetchone()[0] == 0:
            cursor.executemany(
                "INSERT INTO usuarios (nome, email, telefone) VALUES (?, ?, ?)",
                usuarios
            )

        cursor.execute("SELECT COUNT(*) FROM produtos")
        if cursor.fetchone()[0] == 0:
            cursor.executemany(
                "INSERT INTO produtos (nome, categoria, preco, estoque) VALUES (?, ?, ?, ?)",
                produtos
            )

        self.conn.commit()

    # ----- USUARIOS: CRUD -----
    def listar_usuarios(self):
        return self.conn.execute(
            "SELECT id, nome, email, telefone FROM usuarios ORDER BY id"
        ).fetchall()

    def buscar_usuario(self, user_id):
        return self.conn.execute(
            "SELECT id, nome, email, telefone FROM usuarios WHERE id = ?",
            (user_id,)
        ).fetchone()

    def inserir_usuario(self, nome, email, telefone):
        self.conn.execute(
            "INSERT INTO usuarios (nome, email, telefone) VALUES (?, ?, ?)",
            (nome, email, telefone)
        )
        self.conn.commit()

    def atualizar_usuario(self, user_id, nome, email, telefone):
        self.conn.execute(
            "UPDATE usuarios SET nome = ?, email = ?, telefone = ? WHERE id = ?",
            (nome, email, telefone, user_id)
        )
        self.conn.commit()

    def deletar_usuario(self, user_id):
        self.conn.execute("DELETE FROM usuarios WHERE id = ?", (user_id,))
        self.conn.commit()

    # ----- PRODUTOS: CRUD -----
    def listar_produtos(self):
        return self.conn.execute(
            "SELECT id, nome, categoria, preco, estoque FROM produtos ORDER BY id"
        ).fetchall()

    def buscar_produto(self, product_id):
        return self.conn.execute(
            "SELECT id, nome, categoria, preco, estoque FROM produtos WHERE id = ?",
            (product_id,)
        ).fetchone()

    def inserir_produto(self, nome, categoria, preco, estoque):
        self.conn.execute(
            "INSERT INTO produtos (nome, categoria, preco, estoque) VALUES (?, ?, ?, ?)",
            (nome, categoria, preco, estoque)
        )
        self.conn.commit()

    def atualizar_produto(self, product_id, nome, categoria, preco, estoque):
        self.conn.execute(
            """UPDATE produtos
               SET nome = ?, categoria = ?, preco = ?, estoque = ?
               WHERE id = ?""",
            (nome, categoria, preco, estoque, product_id)
        )
        self.conn.commit()

    def deletar_produto(self, product_id):
        self.conn.execute("DELETE FROM produtos WHERE id = ?", (product_id,))
        self.conn.commit()

    def fechar(self):
        self.conn.close()


# ==========================================
# APLICACAO
# ==========================================
class Dashboard(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Dashboard - Sistema de Cadastro")
        self.geometry("1100x700")
        self.minsize(900, 600)

        self.db = Database()
        self.selected_user_id = None
        self.selected_product_id = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.criar_sidebar()
        self.criar_area_trabalho()
        self.mostrar_inicio()

        self.protocol("WM_DELETE_WINDOW", self.ao_fechar)

    def criar_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar, text="MEU SISTEMA", font=ctk.CTkFont(size=22, weight="bold")
        ).pack(pady=(30, 35), padx=15)

        botoes = [
            ("Cadastrar Usuário", self.tela_cadastrar_usuario),
            ("Listar Usuário", self.tela_listar_usuarios),
            ("Cadastrar Produto", self.tela_cadastrar_produto),
            ("Listar Produto", self.tela_listar_produtos),
        ]

        for texto, comando in botoes:
            ctk.CTkButton(
                sidebar, text=texto, height=42, anchor="w", command=comando
            ).pack(fill="x", padx=15, pady=6)

        ctk.CTkButton(
            sidebar,
            text="Sair",
            height=42,
            fg_color="#B83232",
            hover_color="#922B2B",
            command=self.sair
        ).pack(side="bottom", fill="x", padx=15, pady=25)

    def criar_area_trabalho(self):
        self.area = ctk.CTkFrame(self, corner_radius=0, fg_color=("gray95", "gray15"))
        self.area.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        self.area.grid_columnconfigure(0, weight=1)
        self.area.grid_rowconfigure(1, weight=1)

    def limpar_area(self):
        for widget in self.area.winfo_children():
            widget.destroy()

    def titulo_pagina(self, titulo, descricao=""):
        cabecalho = ctk.CTkFrame(self.area, fg_color="transparent")
        cabecalho.grid(row=0, column=0, sticky="ew", padx=30, pady=(25, 15))

        ctk.CTkLabel(
            cabecalho, text=titulo, font=ctk.CTkFont(size=26, weight="bold")
        ).pack(anchor="w")

        if descricao:
            ctk.CTkLabel(
                cabecalho, text=descricao, text_color="gray"
            ).pack(anchor="w", pady=(4, 0))

    def mostrar_inicio(self):
        self.limpar_area()
        self.titulo_pagina("Dashboard", "Bem-vindo ao sistema de gerenciamento.")

        conteudo = ctk.CTkFrame(self.area, fg_color="transparent")
        conteudo.grid(row=1, column=0, sticky="new", padx=30, pady=10)

        total_usuarios = len(self.db.listar_usuarios())
        total_produtos = len(self.db.listar_produtos())

        for coluna, (rotulo, valor) in enumerate([
            ("Usuários cadastrados", total_usuarios),
            ("Produtos cadastrados", total_produtos)
        ]):
            card = ctk.CTkFrame(conteudo, width=250, height=130)
            card.grid(row=0, column=coluna, padx=(0, 15), pady=10, sticky="n")
            card.grid_propagate(False)

            ctk.CTkLabel(card, text=rotulo, font=ctk.CTkFont(size=15)).pack(pady=(25, 5))
            ctk.CTkLabel(
                card, text=str(valor), font=ctk.CTkFont(size=30, weight="bold")
            ).pack()

    # ==========================================
    # FORMULARIOS
    # ==========================================
    def criar_formulario(self, titulo, campos, salvar_callback, valores=None):
        self.limpar_area()
        self.titulo_pagina(titulo, "Preencha os campos e clique em salvar.")

        valores = valores or {}
        form = ctk.CTkFrame(self.area)
        form.grid(row=1, column=0, sticky="new", padx=30, pady=10)
        form.grid_columnconfigure(1, weight=1)

        entradas = {}
        for linha, (chave, rotulo, placeholder) in enumerate(campos):
            ctk.CTkLabel(form, text=rotulo).grid(
                row=linha, column=0, sticky="w", padx=20, pady=12
            )
            entrada = ctk.CTkEntry(form, placeholder_text=placeholder, width=380)
            entrada.grid(row=linha, column=1, sticky="ew", padx=20, pady=12)
            if chave in valores:
                entrada.insert(0, str(valores[chave]))
            entradas[chave] = entrada

        botoes = ctk.CTkFrame(form, fg_color="transparent")
        botoes.grid(row=len(campos), column=0, columnspan=2, sticky="e", padx=20, pady=20)

        ctk.CTkButton(
            botoes, text="Salvar", command=lambda: salvar_callback(entradas)
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            botoes, text="Cancelar", fg_color="gray", command=self.mostrar_inicio
        ).pack(side="left", padx=5)

    def tela_cadastrar_usuario(self):
        self.selected_user_id = None
        campos = [
            ("nome", "Nome", "Digite o nome"),
            ("email", "E-mail", "Digite o e-mail"),
            ("telefone", "Telefone", "Digite o telefone"),
        ]
        self.criar_formulario("Cadastrar usuário", campos, self.salvar_usuario)

    def salvar_usuario(self, entradas):
        nome = entradas["nome"].get().strip()
        email = entradas["email"].get().strip()
        telefone = entradas["telefone"].get().strip()

        if not nome or not email:
            messagebox.showwarning("Validação", "Nome e e-mail são obrigatórios.")
            return

        try:
            if self.selected_user_id:
                self.db.atualizar_usuario(self.selected_user_id, nome, email, telefone)
                messagebox.showinfo("Sucesso", "Usuário atualizado!")
            else:
                self.db.inserir_usuario(nome, email, telefone)
                messagebox.showinfo("Sucesso", "Usuário cadastrado!")
            self.selected_user_id = None
            self.tela_listar_usuarios()
        except sqlite3.IntegrityError:
            messagebox.showerror("Erro", "Este e-mail já está cadastrado.")

    def tela_editar_usuario(self, user_id):
        usuario = self.db.buscar_usuario(user_id)
        if not usuario:
            messagebox.showerror("Erro", "Usuário não encontrado.")
            return

        self.selected_user_id = user_id
        campos = [
            ("nome", "Nome", "Digite o nome"),
            ("email", "E-mail", "Digite o e-mail"),
            ("telefone", "Telefone", "Digite o telefone"),
        ]
        valores = {
            "nome": usuario[1],
            "email": usuario[2],
            "telefone": usuario[3] or ""
        }
        self.criar_formulario("Atualizar usuário", campos, self.salvar_usuario, valores)

    def tela_cadastrar_produto(self):
        self.selected_product_id = None
        campos = [
            ("nome", "Nome do produto", "Digite o nome"),
            ("categoria", "Categoria", "Digite a categoria"),
            ("preco", "Preço", "Ex.: 99.90"),
            ("estoque", "Estoque", "Ex.: 10"),
        ]
        self.criar_formulario("Cadastrar produto", campos, self.salvar_produto)

    def salvar_produto(self, entradas):
        nome = entradas["nome"].get().strip()
        categoria = entradas["categoria"].get().strip()
        preco_texto = entradas["preco"].get().strip().replace(",", ".")
        estoque_texto = entradas["estoque"].get().strip()

        if not nome or not preco_texto or not estoque_texto:
            messagebox.showwarning("Validação", "Nome, preço e estoque são obrigatórios.")
            return

        try:
            preco = float(preco_texto)
            estoque = int(estoque_texto)
            if preco < 0 or estoque < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Dados inválidos", "Informe preço e estoque numéricos e não negativos.")
            return

        if self.selected_product_id:
            self.db.atualizar_produto(
                self.selected_product_id, nome, categoria, preco, estoque
            )
            messagebox.showinfo("Sucesso", "Produto atualizado!")
        else:
            self.db.inserir_produto(nome, categoria, preco, estoque)
            messagebox.showinfo("Sucesso", "Produto cadastrado!")

        self.selected_product_id = None
        self.tela_listar_produtos()

    def tela_editar_produto(self, product_id):
        produto = self.db.buscar_produto(product_id)
        if not produto:
            messagebox.showerror("Erro", "Produto não encontrado.")
            return

        self.selected_product_id = product_id
        campos = [
            ("nome", "Nome do produto", "Digite o nome"),
            ("categoria", "Categoria", "Digite a categoria"),
            ("preco", "Preço", "Ex.: 99.90"),
            ("estoque", "Estoque", "Ex.: 10"),
        ]
        valores = {
            "nome": produto[1],
            "categoria": produto[2] or "",
            "preco": produto[3],
            "estoque": produto[4]
        }
        self.criar_formulario("Atualizar produto", campos, self.salvar_produto, valores)

    # ==========================================
    # TABELAS / LISTAGENS
    # ==========================================
    def criar_tabela(self, colunas, dados, tipo):
        self.limpar_area()
        titulo = "Usuários cadastrados" if tipo == "usuario" else "Produtos cadastrados"
        self.titulo_pagina(titulo, "Selecione um registro e utilize Atualizar ou Deletar.")

        corpo = ctk.CTkFrame(self.area, fg_color="transparent")
        corpo.grid(row=1, column=0, sticky="nsew", padx=30, pady=10)
        corpo.grid_columnconfigure(0, weight=1)
        corpo.grid_rowconfigure(0, weight=1)

        tabela_frame = ctk.CTkFrame(corpo)
        tabela_frame.grid(row=0, column=0, sticky="nsew")
        tabela_frame.grid_columnconfigure(0, weight=1)
        tabela_frame.grid_rowconfigure(0, weight=1)

        tree = ttk.Treeview(tabela_frame, columns=colunas, show="headings", height=16)
        for coluna in colunas:
            tree.heading(coluna, text=coluna.capitalize())
            tree.column(coluna, width=130, anchor="center")

        tree.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        scroll = ttk.Scrollbar(tabela_frame, orient="vertical", command=tree.yview)
        scroll.grid(row=0, column=1, sticky="ns", pady=10)
        tree.configure(yscrollcommand=scroll.set)

        for registro in dados:
            valores = list(registro)
            if tipo == "produto":
                valores[3] = f"R$ {float(valores[3]):.2f}"
            tree.insert("", "end", iid=str(registro[0]), values=valores)

        acoes = ctk.CTkFrame(corpo, width=170)
        acoes.grid(row=0, column=1, sticky="ns", padx=(15, 0))
        acoes.grid_propagate(False)

        ctk.CTkLabel(
            acoes, text="Ações", font=ctk.CTkFont(size=17, weight="bold")
        ).pack(pady=(20, 15), padx=10)

        def obter_id_selecionado():
            selecionado = tree.selection()
            if not selecionado:
                messagebox.showwarning("Atenção", "Selecione um registro na tabela.")
                return None
            return int(selecionado[0])

        if tipo == "usuario":
            ctk.CTkButton(
                acoes,
                text="ATUALIZAR",
                command=lambda: self.acao_editar_usuario(obter_id_selecionado())
            ).pack(fill="x", padx=12, pady=7)

            ctk.CTkButton(
                acoes,
                text="DELETAR",
                fg_color="#B83232",
                hover_color="#922B2B",
                command=lambda: self.acao_deletar_usuario(obter_id_selecionado())
            ).pack(fill="x", padx=12, pady=7)

            ctk.CTkButton(
                acoes,
                text="Novo usuário",
                fg_color="gray",
                command=self.tela_cadastrar_usuario
            ).pack(fill="x", padx=12, pady=(25, 7))
        else:
            ctk.CTkButton(
                acoes,
                text="ATUALIZAR",
                command=lambda: self.acao_editar_produto(obter_id_selecionado())
            ).pack(fill="x", padx=12, pady=7)

            ctk.CTkButton(
                acoes,
                text="DELETAR",
                fg_color="#B83232",
                hover_color="#922B2B",
                command=lambda: self.acao_deletar_produto(obter_id_selecionado())
            ).pack(fill="x", padx=12, pady=7)

            ctk.CTkButton(
                acoes,
                text="Novo produto",
                fg_color="gray",
                command=self.tela_cadastrar_produto
            ).pack(fill="x", padx=12, pady=(25, 7))

    def tela_listar_usuarios(self):
        self.criar_tabela(
            ("ID", "Nome", "E-mail", "Telefone"),
            self.db.listar_usuarios(),
            "usuario"
        )

    def tela_listar_produtos(self):
        self.criar_tabela(
            ("ID", "Nome", "Categoria", "Preço", "Estoque"),
            self.db.listar_produtos(),
            "produto"
        )

    def acao_editar_usuario(self, user_id):
        if user_id is not None:
            self.tela_editar_usuario(user_id)

    def acao_deletar_usuario(self, user_id):
        if user_id is None:
            return
        if messagebox.askyesno("Confirmar", "Deseja realmente deletar este usuário?"):
            self.db.deletar_usuario(user_id)
            self.tela_listar_usuarios()

    def acao_editar_produto(self, product_id):
        if product_id is not None:
            self.tela_editar_produto(product_id)

    def acao_deletar_produto(self, product_id):
        if product_id is None:
            return
        if messagebox.askyesno("Confirmar", "Deseja realmente deletar este produto?"):
            self.db.deletar_produto(product_id)
            self.tela_listar_produtos()

    # ==========================================
    # SAIDA
    # ==========================================
    def sair(self):
        if messagebox.askyesno("Sair", "Deseja fechar o sistema?"):
            self.ao_fechar()

    def ao_fechar(self):
        self.db.fechar()
        self.destroy()


if __name__ == "__main__":
    app = Dashboard()
    app.mainloop()