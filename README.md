# Biblioteca Betel — Sistema de Gestão de Acervo

> Sistema desktop offline para controle do acervo bibliográfico da **Igreja Batista Betel de Mesquita**.  
> Desenvolvido em Python com interface moderna (CustomTkinter), banco de dados local (SQLite) e sem necessidade de internet.

---

## Tecnologias

| Componente | Tecnologia | Versão |
|---|---|---|
| Linguagem | Python | 3.13+ |
| Interface gráfica | CustomTkinter | 5.2.2 |
| Banco de dados | SQLite 3 | (embutido no Python) |
| Hash de senha | bcrypt | 4.1.2 |
| Gráficos | Matplotlib | 3.8.2 |
| Imagens | Pillow | 10.2.0 |
| Empacotamento | PyInstaller | 6.3.0 |

---

## Pré-requisitos

- **Windows 10 ou 11**
- **Python 3.13 ou superior** → [python.org/downloads](https://www.python.org/downloads/)
  - ⚠️ Durante a instalação, marque **"Add Python to PATH"**

---

## Instalação após clonar o repositório

### Passo 1 — Clonar o projeto

```bash
git clone https://github.com/seu-usuario/biblioteca-betel.git
cd biblioteca-betel
```

### Passo 2 — Instalar as dependências

**Opção A — Script automático (recomendado):**

Dê duplo clique em `instalar.bat`.  
O script cria o ambiente virtual `.venv` e instala todas as bibliotecas automaticamente.

**Opção B — Manual via terminal:**

```bash
# Crie o ambiente virtual
python -m venv .venv

# Ative o ambiente
.venv\Scripts\activate

# Instale as dependências
pip install customtkinter==5.2.2 bcrypt==4.1.2 matplotlib==3.8.2 Pillow==10.2.0
```

### Passo 3 — Iniciar a aplicação

**Opção A — Script de inicialização:**

Dê duplo clique em `iniciar.bat` (abre sem janela de terminal visível).

**Opção B — Via terminal:**

```bash
.venv\Scripts\python.exe main.py
# ou, com o ambiente ativado:
python main.py
```

> Na **primeira execução**, o banco de dados `database/biblioteca.db` é criado automaticamente,  
> junto com o usuário administrador padrão e a chave de recuperação de emergência.

---

## Acesso inicial

| Campo | Valor |
|---|---|
| Usuário | `admin` |
| Senha | `admin123` |
| Perfil | Admin Master |

> ⚠️ **Altere a senha após o primeiro acesso** em ⚙ Administração → Usuários → Alterar Senha.

---

## Funcionalidades

| Módulo | Descrição |
|---|---|
| 🏠 Dashboard | Estatísticas em tempo real: total de obras, empréstimos ativos, atrasos e membros |
| 📚 Acervo | Cadastro de obras e exemplares; busca, edição e exclusão |
| 🔄 Empréstimos | Registro, acompanhamento de prazo e devolução; alertas de atraso automáticos |
| 👥 Membros | Cadastro completo de membros com histórico de empréstimos |
| 🔍 Busca Global | Pesquisa simultânea em obras, membros e empréstimos |
| 💾 Backup | Cópia de segurança do banco de dados com um clique |
| ⚙ Administração | Criação de administradores, alteração de senha e logs de auditoria |

### Regras de negócio

- Prazo padrão de empréstimo: **7 dias**
- Cada membro pode ter no máximo **1 empréstimo ativo** por vez
- Alertas de atraso são exibidos automaticamente ao abrir o sistema

### Níveis de permissão

| Ação | Admin | Admin Master |
|---|---|---|
| Cadastrar livros e membros | ✅ | ✅ |
| Registrar empréstimos e devoluções | ✅ | ✅ |
| Dar baixa em exemplares | ❌ | ✅ |
| Excluir obras | ❌ | ✅ |
| Criar/desativar administradores | ❌ | ✅ |

---

## Estrutura do projeto

```
biblioteca-betel/
│
├── main.py                      # Ponto de entrada da aplicação
├── iniciar.bat                  # Inicia o app no Windows (sem terminal visível)
├── instalar.bat                 # Instala dependências e cria o .venv
├── gerar_executavel.bat         # Gera o BibliotecaBetel.exe via PyInstaller
├── verificar_instalacao.bat     # Verifica se o ambiente está correto
├── biblioteca_betel.spec        # Configuração do PyInstaller
├── requirements.txt             # Lista de dependências Python
│
├── app/
│   ├── controllers/             # Orquestração do fluxo de telas
│   ├── services/                # Regras de negócio (auth, livros, empréstimos…)
│   ├── repositories/            # Acesso ao banco de dados (padrão Repository)
│   ├── models/                  # Entidades: Book, Borrower, Loan, User…
│   ├── views/                   # Interface gráfica (CustomTkinter)
│   │   ├── login_view.py        # Tela de login e recuperação de senha
│   │   ├── main_window.py       # Janela principal com sidebar
│   │   ├── dashboard_view.py    # Dashboard com gráficos
│   │   ├── books_view.py        # Módulo de acervo
│   │   ├── loans_view.py        # Módulo de empréstimos
│   │   ├── borrowers_view.py    # Módulo de membros
│   │   ├── search_view.py       # Busca global
│   │   ├── backup_view.py       # Backup
│   │   ├── admin_view.py        # Administração
│   │   └── widgets.py           # Componentes reutilizáveis
│   ├── utils/                   # Validadores, formatadores e helpers
│   └── themes/                  # Paleta de cores e tema CustomTkinter
│
├── database/
│   └── biblioteca.db            # Banco SQLite (gerado na 1ª execução, não versionado)
│
├── logs/                        # Logs de auditoria diários (não versionado)
├── backups/                     # Backups gerados pelo sistema (não versionado)
└── IMG/                         # Logotipo e imagens da identidade visual
```

---

## Gerando o executável (.exe)

Para distribuir o sistema sem necessidade de Python instalado na máquina destino:

```bash
# Com o ambiente virtual ativado:
pip install pyinstaller
pyinstaller biblioteca_betel.spec --clean
```

Ou dê duplo clique em `gerar_executavel.bat`.

O executável final será gerado em `dist/BibliotecaBetel.exe` e pode ser copiado para qualquer máquina Windows.

---

## Recuperação de senha (Esqueci minha senha)

O sistema possui um mecanismo de recuperação de emergência:

- Na tela de login, clique em **"Esqueci minha senha"**
- **Usuários Admin comuns**: o sistema lista os Administradores Master que podem resetar a senha pelo painel de Administração
- **Administradores Master**: podem redefinir a própria senha usando a **Chave de Recuperação de Emergência**

A chave é gerada automaticamente na primeira execução e salva em `database/recovery_key.txt`.  
> ⚠️ Guarde esse arquivo em local seguro. Ele **não é versionado** no repositório por questões de segurança.

---

## Banco de dados — Backup, restauração e exclusão

### Onde fica o banco de dados

O banco de dados SQLite fica em:

```
database/biblioteca.db
```

### Backup manual

1. Feche o sistema completamente
2. Copie o arquivo `database/biblioteca.db` para um local seguro (pendrive, nuvem, etc.)
3. Renomeie a cópia com a data, por exemplo: `biblioteca_2025-06-22.db`

> O sistema também gera backups automáticos via menu **💾 Backup** — os arquivos ficam na pasta `backups/`.

### Restaurar um backup

1. Feche o sistema completamente
2. Renomeie ou exclua o arquivo atual: `database/biblioteca.db`
3. Copie o arquivo de backup para `database/biblioteca.db`
4. Abra o sistema normalmente

### Excluir o banco de dados (zerar tudo)

> ⚠️ **Esta operação apaga todos os dados irreversivelmente.**

1. Feche o sistema completamente
2. Exclua o arquivo `database/biblioteca.db`
3. Na próxima execução, o sistema criará um banco vazio com o usuário `admin` / senha `admin123`

---

## Segurança

- Senhas armazenadas com **bcrypt** (hashing com salt)
- Todos os acessos e ações registrados em **logs de auditoria** (`logs/`)
- Banco de dados **SQLite local** — funciona completamente offline, sem envio de dados
- Chave de recuperação única por instalação, armazenada fora do código

---

## Suporte

Dúvidas ou problemas: entre em contato com o responsável técnico da Igreja Batista Betel de Mesquita.
