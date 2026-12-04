import sqlite3  # Importa o módulo padrão do Python para trabalhar com banco de dados SQLite
import customtkinter as ctk  # Importa a biblioteca CustomTkinter para criar interfaces modernas baseadas em Tkinter
from tkinter import ttk, messagebox  # Importa Treeview/Scrollbar (ttk) e caixas de diálogo (messagebox) do Tkinter

# ==========================================
# CONFIGURACAO
# ==========================================
ctk.set_appearance_mode("light")  # Define o tema visual claro ("light") para a aplicação
ctk.set_default_color_theme("blue")  # Define a paleta de cores padrão como azul

DB_NAME = "dashboard_crud.db"  # Define o nome do arquivo local do banco de dados SQLite


# ==========================================
# BANCO DE DADOS + DADOS INICIAIS
# ==========================================
class Database:  # Classe responsável pela conexão, criação de tabelas e operações CRUD no banco
    def __init__(self, db_name=DB_NAME):  # Construtor da classe recebendo o nome do banco por padrão
        self.conn = sqlite3.connect(db_name)  # Abre (ou cria) a conexão com o arquivo do banco SQLite
        self.conn.execute("PRAGMA foreign_keys = ON")  # Habilita a verificação de chaves estrangeiras no SQLite
        self.create_tables()  # Chama o método que cria as tabelas caso ainda não existam
        self.seed_data()  # Chama o método que insere dados iniciais se as tabelas estiverem vazias

    def create_tables(self):  # Cria as tabelas de usuários e produtos
        cursor = self.conn.cursor()  # Cria um cursor para executar comandos SQL
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                telefone TEXT
            )
        """)  # Cria a tabela 'usuarios' com ID auto-incremental, nome, e-mail único e telefone opcional
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS produtos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                categoria TEXT,
                preco REAL NOT NULL,
                estoque INTEGER NOT NULL DEFAULT 0
            )
        """)  # Cria a tabela 'produtos' com ID, nome, categoria opcional, preço decimal e estoque padrão 0
        self.conn.commit()  # Confirma e salva as alterações estruturais no banco

    def seed_data(self):  # Popula o banco com registros iniciais caso esteja vazio
        usuarios = [  # Lista de tuplas com 10 usuários de exemplo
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

        produtos = [  # Lista de tuplas com 10 produtos de exemplo (nome, categoria, preço, estoque)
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

        cursor = self.conn.cursor()  # Obtém um cursor para consultar e inserir dados
        cursor.execute("SELECT COUNT(*) FROM usuarios")  # Conta quantos usuários existem na tabela
        if cursor.fetchone()[0] == 0:  # Só insere os usuários iniciais se a tabela estiver vazia
            cursor.executemany(  # Insere múltiplos registros de uma vez usando parâmetros seguros (?)
                "INSERT INTO usuarios (nome, email, telefone) VALUES (?, ?, ?)",
                usuarios
            )

        cursor.execute("SELECT COUNT(*) FROM produtos")  # Conta quantos produtos existem na tabela
        if cursor.fetchone()[0] == 0:  # Só insere os produtos iniciais se a tabela estiver vazia
            cursor.executemany(  # Insere múltiplos produtos usando placeholders (?) para evitar SQL injection
                "INSERT INTO produtos (nome, categoria, preco, estoque) VALUES (?, ?, ?, ?)",
                produtos
            )

        self.conn.commit()  # Salva os dados inseridos no banco

    # ----- USUARIOS: CRUD -----
    def listar_usuarios(self):  # Retorna todos os usuários ordenados por ID
        return self.conn.execute(  # Executa o SELECT e retorna diretamente a lista de tuplas via .fetchall()
            "SELECT id, nome, email, telefone FROM usuarios ORDER BY id"
        ).fetchall()

    def buscar_usuario(self, user_id):  # Busca um único usuário pelo seu ID
        return self.conn.execute(  # Executa consulta parametrizada e retorna uma tupla ou None
            "SELECT id, nome, email, telefone FROM usuarios WHERE id = ?",
            (user_id,)
        ).fetchone()

    def inserir_usuario(self, nome, email, telefone):  # Insere um novo usuário na tabela
        self.conn.execute(  # Executa o INSERT com os valores informados
            "INSERT INTO usuarios (nome, email, telefone) VALUES (?, ?, ?)",
            (nome, email, telefone)
        )
        self.conn.commit()  # Efetiva a inserção no banco

    def atualizar_usuario(self, user_id, nome, email, telefone):  # Atualiza dados de um usuário existente
        self.conn.execute(  # Executa o UPDATE filtrando pelo ID do usuário
            "UPDATE usuarios SET nome = ?, email = ?, telefone = ? WHERE id = ?",
            (nome, email, telefone, user_id)
        )
        self.conn.commit()  # Efetiva a atualização no banco

    def deletar_usuario(self, user_id):  # Remove um usuário do banco pelo ID
        self.conn.execute("DELETE FROM usuarios WHERE id = ?", (user_id,))  # Executa o DELETE parametrizado
        self.conn.commit()  # Efetiva a exclusão no banco

    # ----- PRODUTOS: CRUD -----
    def listar_produtos(self):  # Retorna todos os produtos ordenados por ID
        return self.conn.execute(  # Executa o SELECT e devolve todos os registros encontrados
            "SELECT id, nome, categoria, preco, estoque FROM produtos ORDER BY id"
        ).fetchall()

    def buscar_produto(self, product_id):  # Busca um único produto pelo seu ID
        return self.conn.execute(  # Retorna a linha correspondente ao product_id ou None
            "SELECT id, nome, categoria, preco, estoque FROM produtos WHERE id = ?",
            (product_id,)
        ).fetchone()

    def inserir_produto(self, nome, categoria, preco, estoque):  # Insere um novo produto na tabela
        self.conn.execute(  # Executa o INSERT com os dados do produto
            "INSERT INTO produtos (nome, categoria, preco, estoque) VALUES (?, ?, ?, ?)",
            (nome, categoria, preco, estoque)
        )
        self.conn.commit()  # Efetiva a inserção no banco

    def atualizar_produto(self, product_id, nome, categoria, preco, estoque):  # Atualiza um produto existente
        self.conn.execute(  # Executa o UPDATE nos campos do produto para o ID informado
            """UPDATE produtos
               SET nome = ?, categoria = ?, preco = ?, estoque = ?
               WHERE id = ?""",
            (nome, categoria, preco, estoque, product_id)
        )
        self.conn.commit()  # Efetiva a alteração no banco

    def deletar_produto(self, product_id):  # Remove um produto do banco pelo ID
        self.conn.execute("DELETE FROM produtos WHERE id = ?", (product_id,))  # Executa o DELETE parametrizado
        self.conn.commit()  # Efetiva a remoção no banco

    def fechar(self):  # Fecha a conexão com o banco de dados
        self.conn.close()  # Libera o recurso de conexão do SQLite


# ==========================================
# APLICACAO
# ==========================================
class Dashboard(ctk.CTk):  # Janela principal da aplicação herdando de ctk.CTk
    def __init__(self):  # Inicializa a janela, o banco e o layout base
        super().__init__()  # Inicializa a classe base ctk.CTk
        self.title("Dashboard - Sistema de Cadastro")  # Define o título da janela
        self.geometry("1100x700")  # Define o tamanho inicial da janela (largura x altura)
        self.minsize(900, 600)  # Define o tamanho mínimo permitido ao redimensionar

        self.db = Database()  # Instancia a camada de acesso ao banco de dados
        self.selected_user_id = None  # Armazena o ID do usuário em edição (None quando criando novo)
        self.selected_product_id = None  # Armazena o ID do produto em edição (None quando criando novo)

        self.grid_columnconfigure(1, weight=1)  # Faz a coluna 1 (área de trabalho) expandir horizontalmente
        self.grid_rowconfigure(0, weight=1)  # Faz a linha 0 expandir verticalmente

        self.criar_sidebar()  # Monta o menu lateral esquerdo
        self.criar_area_trabalho()  # Monta o painel principal à direita
        self.mostrar_inicio()  # Exibe a tela inicial do dashboard ao abrir

        self.protocol("WM_DELETE_WINDOW", self.ao_fechar)  # Intercepta o clique no 'X' da janela para fechar com segurança

    def criar_sidebar(self):  # Cria a barra lateral de navegação
        sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)  # Frame fixo à esquerda sem bordas arredondadas
        sidebar.grid(row=0, column=0, sticky="nsew")  # Posiciona na coluna 0 preenchendo toda a altura
        sidebar.grid_propagate(False)  # Impede que o conteúdo interno altere a largura fixa de 220px

        ctk.CTkLabel(  # Título do sistema no topo da sidebar
            sidebar, text="MEU SISTEMA", font=ctk.CTkFont(size=22, weight="bold")
        ).pack(pady=(30, 35), padx=15)  # Espaçamento superior, inferior e lateral

        botoes = [  # Lista de tuplas com (texto do botão, função executada ao clicar)
            ("Cadastrar Usuário", self.tela_cadastrar_usuario),
            ("Listar Usuário", self.tela_listar_usuarios),
            ("Cadastrar Produto", self.tela_cadastrar_produto),
            ("Listar Produto", self.tela_listar_produtos),
        ]

        for texto, comando in botoes:  # Cria e empilha cada botão de navegação na sidebar
            ctk.CTkButton(
                sidebar, text=texto, height=42, anchor="w", command=comando
            ).pack(fill="x", padx=15, pady=6)  # Preenche a largura disponível com margens verticais

        ctk.CTkButton(  # Botão vermelho de saída fixado na parte inferior da sidebar
            sidebar,
            text="Sair",
            height=42,
            fg_color="#B83232",
            hover_color="#922B2B",
            command=self.sair
        ).pack(side="bottom", fill="x", padx=15, pady=25)

    def criar_area_trabalho(self):  # Cria o contêiner onde as telas dinâmicas são renderizadas
        self.area = ctk.CTkFrame(self, corner_radius=0, fg_color=("gray95", "gray15"))  # Fundo adaptável a tema claro/escuro
        self.area.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)  # Ocupa a coluna 1 inteira
        self.area.grid_columnconfigure(0, weight=1)  # Permite que o conteúdo interno estique na horizontal
        self.area.grid_rowconfigure(1, weight=1)  # Permite que a linha 1 (conteúdo) estique na vertical

    def limpar_area(self):  # Remove todos os widgets atuais da área de trabalho antes de renderizar outra tela
        for widget in self.area.winfo_children():  # Percorre cada widget filho de self.area
            widget.destroy()  # Destrói o widget para liberar memória e evitar sobreposição

    def titulo_pagina(self, titulo, descricao=""):  # Cria o cabeçalho padrão (título e subtítulo) de cada tela
        cabecalho = ctk.CTkFrame(self.area, fg_color="transparent")  # Frame transparente para o cabeçalho
        cabecalho.grid(row=0, column=0, sticky="ew", padx=30, pady=(25, 15))  # Fixa na linha 0 esticando horizontalmente

        ctk.CTkLabel(  # Rótulo principal da página
            cabecalho, text=titulo, font=ctk.CTkFont(size=26, weight="bold")
        ).pack(anchor="w")  # Alinha à esquerda

        if descricao:  # Só cria o subtítulo se uma descrição for passada
            ctk.CTkLabel(
                cabecalho, text=descricao, text_color="gray"
            ).pack(anchor="w", pady=(4, 0))

    def mostrar_inicio(self):  # Renderiza a tela inicial com cartões de resumo (KPIs)
        self.limpar_area()  # Limpa qualquer tela anterior
        self.titulo_pagina("Dashboard", "Bem-vindo ao sistema de gerenciamento.")  # Define cabeçalho inicial

        conteudo = ctk.CTkFrame(self.area, fg_color="transparent")  # Contêiner para os cartões de contagem
        conteudo.grid(row=1, column=0, sticky="new", padx=30, pady=10)

        total_usuarios = len(self.db.listar_usuarios())  # Obtém a quantidade total de usuários cadastrados
        total_produtos = len(self.db.listar_produtos())  # Obtém a quantidade total de produtos cadastrados

        for coluna, (rotulo, valor) in enumerate([  # Cria um card para cada métrica lado a lado
            ("Usuários cadastrados", total_usuarios),
            ("Produtos cadastrados", total_produtos)
        ]):
            card = ctk.CTkFrame(conteudo, width=250, height=130)  # Card com dimensões fixas
            card.grid(row=0, column=coluna, padx=(0, 15), pady=10, sticky="n")  # Posiciona na linha 0 e coluna correspondente
            card.grid_propagate(False)  # Mantém o tamanho fixo do card

            ctk.CTkLabel(card, text=rotulo, font=ctk.CTkFont(size=15)).pack(pady=(25, 5))  # Texto descritivo do card
            ctk.CTkLabel(  # Número grande exibindo o total
                card, text=str(valor), font=ctk.CTkFont(size=30, weight="bold")
            ).pack()

    # ==========================================
    # FORMULARIOS
    # ==========================================
    def criar_formulario(self, titulo, campos, salvar_callback, valores=None):  # Construtor genérico de formulários (cadastro/edição)
        self.limpar_area()  # Limpa a tela atual
        self.titulo_pagina(titulo, "Preencha os campos e clique em salvar.")  # Cabeçalho do formulário

        valores = valores or {}  # Garante um dicionário vazio caso nenhum valor inicial seja passado
        form = ctk.CTkFrame(self.area)  # Caixa principal do formulário
        form.grid(row=1, column=0, sticky="new", padx=30, pady=10)
        form.grid_columnconfigure(1, weight=1)  # Faz a coluna dos campos de entrada expandir horizontalmente

        entradas = {}  # Dicionário que mapeará cada chave de campo ao seu widget CTkEntry
        for linha, (chave, rotulo, placeholder) in enumerate(campos):  # Cria rótulo e campo para cada item
            ctk.CTkLabel(form, text=rotulo).grid(
                row=linha, column=0, sticky="w", padx=20, pady=12
            )
            entrada = ctk.CTkEntry(form, placeholder_text=placeholder, width=380)  # Campo de texto
            entrada.grid(row=linha, column=1, sticky="ew", padx=20, pady=12)
            if chave in valores:  # Se estiver editando, preenche o campo com o valor atual
                entrada.insert(0, str(valores[chave]))
            entradas[chave] = entrada  # Guarda referência do campo para leitura posterior

        botoes = ctk.CTkFrame(form, fg_color="transparent")  # Contêiner para botões Salvar e Cancelar
        botoes.grid(row=len(campos), column=0, columnspan=2, sticky="e", padx=20, pady=20)  # Alinha à direita na última linha

        ctk.CTkButton(  # Botão Salvar que chama o callback passando os campos preenchidos
            botoes, text="Salvar", command=lambda: salvar_callback(entradas)
        ).pack(side="left", padx=5)

        ctk.CTkButton(  # Botão Cancelar que volta para a tela inicial
            botoes, text="Cancelar", fg_color="gray", command=self.mostrar_inicio
        ).pack(side="left", padx=5)

    def tela_cadastrar_usuario(self):  # Abre o formulário vazio para cadastrar um novo usuário
        self.selected_user_id = None  # Garante que não há ID selecionado (modo criação)
        campos = [  # Definição dos campos do formulário de usuário
            ("nome", "Nome", "Digite o nome"),
            ("email", "E-mail", "Digite o e-mail"),
            ("telefone", "Telefone", "Digite o telefone"),
        ]
        self.criar_formulario("Cadastrar usuário", campos, self.salvar_usuario)  # Renderiza o formulário

    def salvar_usuario(self, entradas):  # Valida e salva (insere ou atualiza) um usuário no banco
        nome = entradas["nome"].get().strip()  # Lê e remove espaços extras do nome
        email = entradas["email"].get().strip()  # Lê e remove espaços extras do e-mail
        telefone = entradas["telefone"].get().strip()  # Lê e remove espaços extras do telefone

        if not nome or not email:  # Valida campos obrigatórios
            messagebox.showwarning("Validação", "Nome e e-mail são obrigatórios.")
            return  # Interrompe o salvamento se faltar dado obrigatório

        try:  # Tenta inserir ou atualizar tratando violação de e-mail único
            if self.selected_user_id:  # Se há um ID selecionado, atualiza o registro existente
                self.db.atualizar_usuario(self.selected_user_id, nome, email, telefone)
                messagebox.showinfo("Sucesso", "Usuário atualizado!")
            else:  # Caso contrário, insere um novo usuário
                self.db.inserir_usuario(nome, email, telefone)
                messagebox.showinfo("Sucesso", "Usuário cadastrado!")
            self.selected_user_id = None  # Reseta o ID selecionado após salvar
            self.tela_listar_usuarios()  # Redireciona para a listagem atualizada de usuários
        except sqlite3.IntegrityError:  # Captura erro caso o e-mail já exista no banco (coluna UNIQUE)
            messagebox.showerror("Erro", "Este e-mail já está cadastrado.")

    def tela_editar_usuario(self, user_id):  # Carrega um usuário existente no formulário para edição
        usuario = self.db.buscar_usuario(user_id)  # Busca os dados atuais do usuário no banco
        if not usuario:  # Exibe erro se o registro não for encontrado
            messagebox.showerror("Erro", "Usuário não encontrado.")
            return

        self.selected_user_id = user_id  # Armazena o ID do usuário que será atualizado
        campos = [  # Campos do formulário de usuário
            ("nome", "Nome", "Digite o nome"),
            ("email", "E-mail", "Digite o e-mail"),
            ("telefone", "Telefone", "Digite o telefone"),
        ]
        valores = {  # Mapeia os dados do banco para preencher os campos
            "nome": usuario[1],
            "email": usuario[2],
            "telefone": usuario[3] or ""
        }
        self.criar_formulario("Atualizar usuário", campos, self.salvar_usuario, valores)  # Abre formulário preenchido

    def tela_cadastrar_produto(self):  # Abre o formulário vazio para cadastrar um novo produto
        self.selected_product_id = None  # Garante modo de criação (sem ID selecionado)
        campos = [  # Definição dos campos do formulário de produto
            ("nome", "Nome do produto", "Digite o nome"),
            ("categoria", "Categoria", "Digite a categoria"),
            ("preco", "Preço", "Ex.: 99.90"),
            ("estoque", "Estoque", "Ex.: 10"),
        ]
        self.criar_formulario("Cadastrar produto", campos, self.salvar_produto)  # Renderiza o formulário

    def salvar_produto(self, entradas):  # Valida e salva (insere ou atualiza) um produto no banco
        nome = entradas["nome"].get().strip()  # Lê o nome do produto
        categoria = entradas["categoria"].get().strip()  # Lê a categoria do produto
        preco_texto = entradas["preco"].get().strip().replace(",", ".")  # Aceita vírgula decimal convertendo para ponto
        estoque_texto = entradas["estoque"].get().strip()  # Lê o estoque como texto

        if not nome or not preco_texto or not estoque_texto:  # Verifica campos obrigatórios
            messagebox.showwarning("Validação", "Nome, preço e estoque são obrigatórios.")
            return

        try:  # Converte e valida tipos numéricos não negativos
            preco = float(preco_texto)  # Converte preço para float
            estoque = int(estoque_texto)  # Converte estoque para inteiro
            if preco < 0 or estoque < 0:  # Impede valores negativos
                raise ValueError
        except ValueError:  # Exibe mensagem amigável se preço ou estoque forem inválidos
            messagebox.showerror("Dados inválidos", "Informe preço e estoque numéricos e não negativos.")
            return

        if self.selected_product_id:  # Atualiza produto existente se houver ID selecionado
            self.db.atualizar_produto(
                self.selected_product_id, nome, categoria, preco, estoque
            )
            messagebox.showinfo("Sucesso", "Produto atualizado!")
        else:  # Insere novo produto caso contrário
            self.db.inserir_produto(nome, categoria, preco, estoque)
            messagebox.showinfo("Sucesso", "Produto cadastrado!")

        self.selected_product_id = None  # Limpa o ID selecionado
        self.tela_listar_produtos()  # Redireciona para a listagem de produtos

    def tela_editar_produto(self, product_id):  # Carrega um produto existente no formulário para edição
        produto = self.db.buscar_produto(product_id)  # Busca o produto no banco pelo ID
        if not produto:  # Trata caso o produto não exista
            messagebox.showerror("Erro", "Produto não encontrado.")
            return

        self.selected_product_id = product_id  # Guarda o ID do produto em edição
        campos = [  # Campos do formulário de produto
            ("nome", "Nome do produto", "Digite o nome"),
            ("categoria", "Categoria", "Digite a categoria"),
            ("preco", "Preço", "Ex.: 99.90"),
            ("estoque", "Estoque", "Ex.: 10"),
        ]
        valores = {  # Preenche valores atuais do produto
            "nome": produto[1],
            "categoria": produto[2] or "",
            "preco": produto[3],
            "estoque": produto[4]
        }
        self.criar_formulario("Atualizar produto", campos, self.salvar_produto, valores)  # Abre formulário preenchido

    # ==========================================
    # TABELAS / LISTAGENS
    # ==========================================
    def criar_tabela(self, colunas, dados, tipo):  # Renderiza uma tabela Treeview com barra lateral de ações
        self.limpar_area()  # Limpa a tela atual
        titulo = "Usuários cadastrados" if tipo == "usuario" else "Produtos cadastrados"  # Define título conforme o tipo
        self.titulo_pagina(titulo, "Selecione um registro e utilize Atualizar ou Deletar.")  # Cabeçalho da listagem

        corpo = ctk.CTkFrame(self.area, fg_color="transparent")  # Contêiner principal da listagem
        corpo.grid(row=1, column=0, sticky="nsew", padx=30, pady=10)
        corpo.grid_columnconfigure(0, weight=1)  # Coluna da tabela expande horizontalmente
        corpo.grid_rowconfigure(0, weight=1)  # Linha da tabela expande verticalmente

        tabela_frame = ctk.CTkFrame(corpo)  # Frame que envolve a Treeview e a barra de rolagem
        tabela_frame.grid(row=0, column=0, sticky="nsew")
        tabela_frame.grid_columnconfigure(0, weight=1)
        tabela_frame.grid_rowconfigure(0, weight=1)

        tree = ttk.Treeview(tabela_frame, columns=colunas, show="headings", height=16)  # Cria tabela com cabeçalhos
        for coluna in colunas:  # Configura título e largura/alinhamento de cada coluna
            tree.heading(coluna, text=coluna.capitalize())
            tree.column(coluna, width=130, anchor="center")

        tree.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)  # Posiciona a tabela

        scroll = ttk.Scrollbar(tabela_frame, orient="vertical", command=tree.yview)  # Barra de rolagem vertical
        scroll.grid(row=0, column=1, sticky="ns", pady=10)  # Posiciona ao lado direito da tabela
        tree.configure(yscrollcommand=scroll.set)  # Vincula a rolagem da tabela à scrollbar

        for registro in dados:  # Insere cada linha retornada do banco na Treeview
            valores = list(registro)  # Converte a tupla em lista para poder formatar valores
            if tipo == "produto":  # Formata o preço (índice 3) como moeda em Reais (R$)
                valores[3] = f"R$ {float(valores[3]):.2f}"
            tree.insert("", "end", iid=str(registro[0]), values=valores)  # Usa o ID do registro como iid da linha

        acoes = ctk.CTkFrame(corpo, width=170)  # Painel lateral direito com botões de ação sobre a linha selecionada
        acoes.grid(row=0, column=1, sticky="ns", padx=(15, 0))
        acoes.grid_propagate(False)  # Mantém largura fixa de 170px

        ctk.CTkLabel(  # Título do painel de ações
            acoes, text="Ações", font=ctk.CTkFont(size=17, weight="bold")
        ).pack(pady=(20, 15), padx=10)

        def obter_id_selecionado():  # Função auxiliar que retorna o ID da linha selecionada ou avisa o usuário
            selecionado = tree.selection()  # Retorna tupla com os iids selecionados
            if not selecionado:  # Se nenhuma linha foi clicada, mostra aviso
                messagebox.showwarning("Atenção", "Selecione um registro na tabela.")
                return None
            return int(selecionado[0])  # Converte o iid (que é o ID no banco) para inteiro

        if tipo == "usuario":  # Botões específicos para o CRUD de usuários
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
        else:  # Botões específicos para o CRUD de produtos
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

    def tela_listar_usuarios(self):  # Exibe a tabela de usuários com os dados atuais do banco
        self.criar_tabela(
            ("ID", "Nome", "E-mail", "Telefone"),
            self.db.listar_usuarios(),
            "usuario"
        )

    def tela_listar_produtos(self):  # Exibe a tabela de produtos com os dados atuais do banco
        self.criar_tabela(
            ("ID", "Nome", "Categoria", "Preço", "Estoque"),
            self.db.listar_produtos(),
            "produto"
        )

    def acao_editar_usuario(self, user_id):  # Abre a tela de edição se um ID válido foi selecionado
        if user_id is not None:
            self.tela_editar_usuario(user_id)

    def acao_deletar_usuario(self, user_id):  # Solicita confirmação e exclui o usuário selecionado
        if user_id is None:
            return
        if messagebox.askyesno("Confirmar", "Deseja realmente deletar este usuário?"):
            self.db.deletar_usuario(user_id)  # Exclui no banco
            self.tela_listar_usuarios()  # Atualiza a tabela na tela

    def acao_editar_produto(self, product_id):  # Abre a tela de edição se um ID válido foi selecionado
        if product_id is not None:
            self.tela_editar_produto(product_id)

    def acao_deletar_produto(self, product_id):  # Solicita confirmação e exclui o produto selecionado
        if product_id is None:
            return
        if messagebox.askyesno("Confirmar", "Deseja realmente deletar este produto?"):
            self.db.deletar_produto(product_id)  # Exclui no banco
            self.tela_listar_produtos()  # Atualiza a tabela na tela

    # ==========================================
    # SAIDA
    # ==========================================
    def sair(self):  # Pede confirmação ao clicar no botão Sair da sidebar
        if messagebox.askyesno("Sair", "Deseja fechar o sistema?"):
            self.ao_fechar()

    def ao_fechar(self):  # Encerra a conexão com o SQLite e destrói a janela principal
        self.db.fechar()
        self.destroy()


if __name__ == "__main__":  # Garante que a aplicação só rode ao executar este arquivo diretamente
    app = Dashboard()  # Cria a instância da janela principal
    app.mainloop()  # Inicia o loop de eventos da interface gráfica