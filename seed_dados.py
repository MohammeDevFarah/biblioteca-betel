r"""
Seed de dados para testes da Biblioteca Betel.
Insere 100 obras cristas + exemplares, 200 membros e emprestimos variados.
Execute: .venv\Scripts\python.exe seed_dados.py
"""
import sys, sqlite3, random, bcrypt
from datetime import date, timedelta
from pathlib import Path

DB_PATH = Path(__file__).parent / "database" / "biblioteca.db"
DB_PATH.parent.mkdir(exist_ok=True)

random.seed(42)

# ── 100 obras cristãs ─────────────────────────────────────────────────────────
OBRAS = [
    ("Teologia Sistemática",                   "Wayne Grudem",            "Vida Nova",        "2010", "Teologia Sistemática",  ""),
    ("Teologia Sistemática",                   "Louis Berkhof",           "Cultura Cristã",   "2012", "Teologia Sistemática",  ""),
    ("Teologia Sistemática",                   "Charles Hodge",           "Editora Fiel",     "2015", "Teologia Sistemática",  ""),
    ("Fundamentos da Fé Cristã",               "James Montgomery Boice",  "Cultura Cristã",   "2009", "Teologia Sistemática",  ""),
    ("O Conhecimento do Deus Santo",           "A.W. Tozer",              "Vida Nova",        "2011", "Teologia Sistemática",  ""),
    ("Confissão de Fé de Westminster",         "Assembleia de Westminster","Cultura Cristã",   "2014", "Teologia Sistemática",  ""),
    ("Compêndio de Teologia Cristã",           "William Barclay",         "Novo Século",      "2008", "Teologia Sistemática",  ""),
    ("Introdução à Teologia Sistemática",      "Paul Tillich",            "Sinodal",          "2005", "Teologia Sistemática",  ""),
    ("Dogmática Cristã",                       "Karl Barth",              "Sinodal",          "2016", "Teologia Sistemática",  ""),
    ("Teologia para Hoje",                     "Millard Erickson",        "Shedd Publicações","2013", "Teologia Sistemática",  ""),

    ("Teologia Bíblica do Antigo Testamento",  "Walter Kaiser",           "Editora Fiel",     "2007", "Teologia Bíblica",      ""),
    ("Teologia Bíblica do Novo Testamento",    "Thomas Schreiner",        "Cultura Cristã",   "2016", "Teologia Bíblica",      ""),
    ("O Desdobramento das Escrituras",         "Graeme Goldsworthy",      "Editora Fiel",     "2002", "Teologia Bíblica",      ""),
    ("Cristo e o Cânon do Antigo Testamento",  "R. T. France",            "Vida Nova",        "2009", "Teologia Bíblica",      ""),
    ("A Bíblia e o Futuro",                    "Anthony Hoekema",         "Cultura Cristã",   "2012", "Teologia Bíblica",      ""),
    ("Introdução à Teologia Bíblica",          "Geerhardus Vos",          "Editora Fiel",     "2010", "Teologia Bíblica",      ""),
    ("Reino de Deus nas Escrituras",           "Dennis Johnson",          "Editora Fiel",     "2013", "Teologia Bíblica",      ""),
    ("A Profecia Bíblica",                     "Wayne Grudem",            "Vida Nova",        "2003", "Teologia Bíblica",      ""),

    ("A História da Igreja Cristã",            "Philip Schaff",           "CPAD",             "2014", "Teologia Histórica",    ""),
    ("O Desenvolvimento da Teologia Cristã",   "Justo González",          "Editora Fiel",     "2011", "Teologia Histórica",    ""),
    ("Reformadores e Teólogos",                "Timothy George",          "Cultura Cristã",   "2009", "Teologia Histórica",    ""),
    ("Patrística",                             "Hubertus Drobner",        "Paulus",           "2008", "Teologia Histórica",    ""),
    ("A Reforma Protestante",                  "Roland Bainton",          "Novo Século",      "2003", "Teologia Histórica",    ""),
    ("Aqui Estou - Lutero",                    "Roland Bainton",          "Novo Século",      "2005", "Teologia Histórica",    ""),
    ("João Calvino: Uma Vida",                 "Herman Selderhuis",       "Cultura Cristã",   "2009", "Teologia Histórica",    ""),

    ("Pregando Cristo Hoje",                   "Timothy Keller",          "Vida Nova",        "2012", "Teologia Prática",      ""),
    ("Aconselhamento Bíblico",                 "Jay Adams",               "Editora Fiel",     "2001", "Teologia Prática",      ""),
    ("A Cura da Alma",                         "John Calvin",             "Editora Fiel",     "2008", "Teologia Prática",      ""),
    ("Missões e a Igreja Local",               "John Piper",              "Editora Fiel",     "2010", "Teologia Prática",      ""),
    ("O Pastorado",                            "Charles Jefferson",       "Editora Fiel",     "2004", "Teologia Prática",      ""),
    ("Liderança Espiritual",                   "J. Oswald Sanders",       "Vida Nova",        "2014", "Teologia Prática",      ""),
    ("Culto a Deus",                           "Terry Johnson",           "Editora Fiel",     "2011", "Teologia Prática",      ""),
    ("A Arte de Aconselhar",                   "David Powlison",          "Editora Fiel",     "2016", "Teologia Prática",      ""),
    ("Evangelismo e a Soberania de Deus",      "J. I. Packer",            "Editora Fiel",     "2009", "Teologia Prática",      ""),
    ("A Marca da Igreja",                      "Mark Dever",              "Editora Fiel",     "2006", "Teologia Prática",      ""),

    ("Comentário Bíblico Moody",               "Vários Autores",          "Editora Vida",     "2010", "Comentário Bíblico",    ""),
    ("Comentário Bíblico William MacDonald",   "William MacDonald",       "Editora Bíblica",  "2007", "Comentário Bíblico",    ""),
    ("Novo Comentário Bíblico",                "Donald Guthrie",          "Cultura Cristã",   "2009", "Comentário Bíblico",    ""),
    ("Comentário Expositivo de Romanos",       "Martyn Lloyd-Jones",      "Editora Fiel",     "2002", "Comentário Bíblico",    ""),
    ("Comentário de Efésios",                  "John MacArthur",          "Editora Fiel",     "2008", "Comentário Bíblico",    ""),
    ("Comentário de João",                     "Frederic Godet",          "Editora Fiel",     "2006", "Comentário Bíblico",    ""),
    ("O Sermão da Montanha",                   "Martyn Lloyd-Jones",      "Editora Fiel",     "2003", "Comentário Bíblico",    ""),
    ("Comentário de Apocalipse",               "William Hendriksen",      "Editora Fiel",     "2005", "Comentário Bíblico",    ""),
    ("O Tesouro de Davi - Salmos",             "Charles Haddon Spurgeon", "Editora Fiel",     "2012", "Comentário Bíblico",    ""),
    ("Comentário do Novo Testamento",          "Matthew Henry",           "CPAD",             "2013", "Comentário Bíblico",    ""),

    ("Autobiografia de Charles Spurgeon",      "Charles Haddon Spurgeon", "Editora Fiel",     "2010", "Biografia",             ""),
    ("George Whitefield: O Pregador de Deus",  "Arnold Dallimore",        "Editora Fiel",     "2009", "Biografia",             ""),
    ("Jonathan Edwards: A Life",               "George Marsden",          "Editora Fiel",     "2011", "Biografia",             ""),
    ("Hudson Taylor - A Obra de Sua Vida",     "Howard Taylor",           "Editora Fiel",     "2007", "Biografia",             ""),
    ("Jim Elliot: Não é Tolo Quem Dá",         "Elizabeth Elliot",        "Vida Nova",        "2004", "Biografia",             ""),
    ("Amy Carmichael",                         "Elisabeth Elliot",        "Editora Fiel",     "2006", "Biografia",             ""),
    ("George Müller: O Homem da Fé",           "Roger Steer",             "Editora Fiel",     "2008", "Biografia",             ""),
    ("William Tyndale",                        "David Daniell",           "Editora Fiel",     "2013", "Biografia",             ""),
    ("Lutero - Uma Biografia",                 "Heiko Oberman",           "Companhia das Letras","2003","Biografia",            ""),
    ("Calvino - Uma Biografia",                "Bruce Gordon",            "Editora Fiel",     "2014", "Biografia",             ""),
    ("A Paz de Deus",                          "Corrie ten Boom",         "Vida Nova",        "2001", "Biografia",             ""),
    ("Preso por Cristo",                       "Dietrich Bonhoeffer",     "Ultimato",         "2006", "Biografia",             ""),

    ("O Progresso do Peregrino",               "John Bunyan",             "Editora Fiel",     "2009", "História da Igreja",    ""),
    ("Os Puritanos",                           "Leland Ryken",            "Cultura Cristã",   "2012", "História da Igreja",    ""),
    ("A Reforma e a Teologia Reformada",       "Herman Bavinck",          "Editora Fiel",     "2015", "História da Igreja",    ""),
    ("Breve História da Igreja",               "Earle Cairns",            "Vida Nova",        "2008", "História da Igreja",    ""),
    ("O Despertar Evangélico",                 "Iain Murray",             "Editora Fiel",     "2010", "História da Igreja",    ""),
    ("Os Batistas",                            "Tom Nettles",             "Editora Fiel",     "2007", "História da Igreja",    ""),
    ("O Espírito e a Igreja",                  "Michael Green",           "ABU",              "2004", "História da Igreja",    ""),

    ("Mero Cristianismo",                      "C.S. Lewis",              "Vida Nova",        "2011", "Apologética",           ""),
    ("O Problema do Sofrimento",               "C.S. Lewis",              "Vida Nova",        "2009", "Apologética",           ""),
    ("Cartas de um Diabo ao Seu Aprendiz",     "C.S. Lewis",              "Vida Nova",        "2006", "Apologética",           ""),
    ("A Fé na Era da Razão",                   "Francis Schaeffer",       "Editora Fiel",     "2011", "Apologética",           ""),
    ("Deus Está nas Cidades",                  "Tim Keller",              "Vida Nova",        "2014", "Apologética",           ""),
    ("O Deus que Não Cala",                    "Albert Mohler",           "Editora Fiel",     "2016", "Apologética",           ""),
    ("Evidência que Exige um Veredito",        "Josh McDowell",           "Editora Candeia",  "2008", "Apologética",           ""),
    ("O Caso de Cristo",                       "Lee Strobel",             "Vida Nova",        "2002", "Apologética",           ""),
    ("Deus Não Está Morto",                    "Rice Broocks",            "Thomas Nelson",    "2015", "Apologética",           ""),
    ("Razões Para Crer",                       "R.C. Sproul",             "Editora Fiel",     "2009", "Apologética",           ""),

    ("Não Desperdice sua Vida",                "John Piper",              "Editora Fiel",     "2004", "Devocional",            ""),
    ("O Desejo de Todas as Nações",            "John Piper",              "Editora Fiel",     "2006", "Devocional",            ""),
    ("Deus é o Evangelho",                     "John Piper",              "Editora Fiel",     "2008", "Devocional",            ""),
    ("Em Cristo Jesus",                        "Watchman Nee",            "Vida Nova",        "2003", "Devocional",            ""),
    ("O Normal do Cristão",                    "Watchman Nee",            "Vida Nova",        "2001", "Devocional",            ""),
    ("Oração",                                 "O. Hallesby",             "Editora Fiel",     "2007", "Devocional",            ""),
    ("A Prática da Presença de Deus",          "Irmão Lourenço",          "Editora Fiel",     "2010", "Devocional",            ""),
    ("A Imitação de Cristo",                   "Tomás de Kempis",         "Editora Fiel",     "2008", "Devocional",            ""),
    ("Graça Abundante",                        "John Bunyan",             "Editora Fiel",     "2006", "Devocional",            ""),
    ("Confissões",                             "Agostinho de Hipona",     "Paulus",           "2012", "Devocional",            ""),
    ("Meditações",                             "Martinho Lutero",         "Editora Fiel",     "2005", "Devocional",            ""),
    ("My Utmost for His Highest",              "Oswald Chambers",         "Discovery House",  "2012", "Devocional",            ""),

    ("A Soberania de Deus",                    "Arthur Pink",             "Editora Fiel",     "2003", "Doutrina",              ""),
    ("As Doutrinas da Graça",                  "James Boice",             "Cultura Cristã",   "2007", "Doutrina",              ""),
    ("A Expiação de Cristo",                   "John Murray",             "Editora Fiel",     "2000", "Doutrina",              ""),
    ("A Perseverança dos Santos",              "Thomas Watson",           "Editora Fiel",     "2005", "Doutrina",              ""),
    ("O Espírito Santo",                       "John Owen",               "Editora Fiel",     "2004", "Doutrina",              ""),
    ("A Justificação pela Fé",                 "R.C. Sproul",             "Editora Fiel",     "2011", "Doutrina",              ""),
    ("As Cinco Solas da Reforma",              "Vários Autores",          "Cultura Cristã",   "2013", "Doutrina",              ""),
    ("Doutrina Batista",                       "Augustus Strong",         "CPAD",             "2003", "Doutrina",              ""),
    ("Eleição e Predestinação",                "Jonathan Edwards",        "Editora Fiel",     "2009", "Doutrina",              ""),
    ("A Busca pela Santidade",                 "Jerry Bridges",           "Editora Fiel",     "2006", "Doutrina",              ""),
    ("Casamento para a Glória de Deus",        "John Piper",              "Editora Fiel",     "2010", "Outro Tema",            "Família e Casamento"),
    ("A Batalha Espiritual",                   "Clinton Arnold",          "Vida Nova",        "2003", "Outro Tema",            "Guerra Espiritual"),
    ("A Volta do Filho Pródigo",               "Henri Nouwen",            "Vozes",            "2012", "Outro Tema",            "Espiritualidade"),
    ("Sexo, Romance e Relacionamentos",        "Gary Thomas",             "Editora Fiel",     "2008", "Outro Tema",            "Família e Casamento"),
]

# ── 200 membros ───────────────────────────────────────────────────────────────
NOMES = [
    "Ana Silva","Bruno Santos","Carla Oliveira","Daniel Costa","Eduarda Ferreira",
    "Felipe Lima","Gabriela Souza","Henrique Pereira","Isabela Martins","João Alves",
    "Karen Rodrigues","Lucas Carvalho","Mariana Gomes","Nelson Ribeiro","Olivia Araújo",
    "Paulo Melo","Quintino Dias","Raquel Barbosa","Samuel Nascimento","Tatiana Vieira",
    "Ulisses Monteiro","Vanessa Cardoso","Wagner Ramos","Wanderleia Fernandes","Yara Torres",
    "Zilda Moreira","Alexandre Pinto","Beatriz Castro","Carlos Moura","Daniela Freitas",
    "Eliane Correia","Fabricio Neves","Gisele Teixeira","Heraldo Machado","Ingrid Lopes",
    "Jonas Mendes","Kelly Braga","Leandro Cunha","Marta Peixoto","Nilton Faria",
    "Odete Campos","Pedro Guimarães","Rosana Sales","Renato Sousa","Sandra Luz",
    "Thiago Borges","Ursula Rocha","Valdeci Cruz","Wanda Medeiros","Xisto Batista",
    "Yasmin Fonseca","Zulma Cavalcanti","André Magalhães","Bruna Azevedo","Cláudio Vasconcelos",
    "Denise Pacheco","Everaldo Quaresma","Fátima Andrade","Gilson Morais","Helena Tavares",
    "Igor Rezende","Joana Silveira","Kelson Porto","Laura Simões","Marcos Alencar",
    "Neide Bastos","Orlando Leite","Patrícia Fontes","Quirino Coutinho","Roberta Rangel",
    "Sérgio Bessa","Terezinha Matos","Umberto Figueiredo","Veridiana Lacerda","Wanderley Paiva",
    "Xênia Evangelista","Yolanda Teles","Zelinda Herculano","Adriano Valente","Bárbara Pinheiro",
    "Cássio Drummond","Débora Chagas","Estevão Queiroz","Flávia Chaves","Gustavo Lobato",
    "Hilda Quaresma","Ivan Nogueira","Josefa Esteves","Kleber Duarte","Letícia Dornelas",
    "Márcio Lustosa","Nara Couto","Otávio Prates","Priscila Severo","Rogério Vasconcellos",
    "Rosângela Leão","Sidinei Trindade","Tânia Bueno","Ulrich Brennand","Vera Schütz",
    "Wilson Schubert","Xênia Krüger","Yuri Bonetti","Zenaide Marchand","Afonso Furtado",
    "Benedita Queiroga","Clóvis Dorneles","Dilma Assunção","Ernestina Sabino","Florinda Galvão",
    "Gonçalo Madureira","Hortência Vilela","Iracema Beltrão","Juraci Ventura","Keila Barros",
    "Lindalva Coelho","Manoel Regis","Nadir Amorim","Osvaldo Tenório","Palmira Alencar",
    "Raimundo Celestino","Sebastiana Moreno","Tobias Uchoa","Umbelina Prado","Valentim Amorim",
    "Wilma Cavalcante","Yolanda Salomão","Zuza Belém","Adão Evangelista","Benedito Souza",
    "Célia Brandão","Darlene Studart","Ezequiel Prates","Filomena Alencar","Getúlio Varela",
    "Helena Dantas","Iraci Dantas","Juracy Holanda","Kássia Dantas","Liberato Brito",
    "Manoela Canuto","Noêmia Castelo","Osório Sampaio","Percival Carmo","Quirina Rios",
    "Rosalvo Arruda","Solemar Silveira","Tereza Guedes","Uvaldo Macedo","Vitória Meireles",
    "Walcir Albuquerque","Alcides Ximenes","Betânia Nóbrega","Ciro Vilaça","Dóris Andrade",
    "Eliete Cândido","Fenelon Saraiva","Genoveva Carneiro","Horácio Nóbrega","Isaura Leandro",
    "Klauber Menezes","Lívio Alencar","Mirian Sabino","Nicanor Mota","Oceano Barbosa",
    "Perpétua Leal","Rosinda Fonsêca","Simeão Pires","Talita Noronha","Ubaldo Fontes",
    "Viviane Estrela","Wallison Alves","Yarlene Santos","Zilda Gouveia","Augusto Bezerra",
    "Benigna Marcelino","Cândido Vieira","Dalva Siqueira","Epitácio Araújo","Gentil Ferreira",
    "Hermínia Lemos","Ivanira Costa","Jacinto Queiroz","Kiara Marinho","Leocádia Borba",
    "Misael Dantas","Nilvando Maciel","Otília Carvalho","Plácido Furtado","Romildo Figueiredo",
    "Simara Macedo","Tarcila Ribeiro","Vanda Cordeiro","Afranio Nunes","Benvinda Rios",
    "Celestino Alves","Dalziza Sousa","Edileusa Castro","Fábia Macedo","Gemilson Ribeiro",
    "Hozana Oliveira","Ildomar Costa","Joceline Melo","Landerson Barros","Marcilene Sousa",
    "Nirleide Santos","Odemar Cavalcante","Procópio Lima","Quezia Medeiros","Ruimar Fernandes",
    "Suelane Rocha","Teídes Vieira","Valdirene Mota","Alcimar Paiva","Betânia Vasconcelos",
    "Cornélio Saraiva","Dandara Queiroga","Elton Albuquerque","Francisca Leandro","Gertrudes Mota",
    "Hildegard Souza","Irlan Ferreira","Jeferson Barros","Keliane Rodrigues","Ludmila Alencar",
    "Maurício Dantas","Neuza Cavalcante","Osmar Figueiredo","Patrocínio Lima","Rosimary Macedo",
]

DOMINIOS = ["gmail.com","hotmail.com","yahoo.com.br","icloud.com","outlook.com"]

def email(nome):
    p = nome.lower()
    for a,b in [("á","a"),("ã","a"),("â","a"),("é","e"),("ê","e"),("í","i"),
                ("ó","o"),("ô","o"),("õ","o"),("ú","u"),("ç","c"),("ü","u")]:
        p = p.replace(a, b)
    pts = p.split()
    base = f"{pts[0]}.{pts[-1]}" if len(pts)>1 else pts[0]
    return f"{base}{random.randint(1,99)}@{random.choice(DOMINIOS)}"

def wpp():
    ddd = random.choice(["21","22","24","27","31","41","51","61","71","81","85"])
    n = f"9{random.randint(10000,99999)}{random.randint(1000,9999)}"
    return f"({ddd}) {n[:5]}-{n[5:9]}"

def tel():
    ddd = random.choice(["21","22","31","41","51","61","71","81","85"])
    n = f"{random.randint(3000,3999)}{random.randint(1000,9999)}"
    return f"({ddd}) {n[:4]}-{n[4:]}"


def main():
    force = "--force" in sys.argv

    if force and DB_PATH.exists():
        DB_PATH.unlink()
        print("Banco apagado, recriando do zero...")

    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA journal_mode=WAL")

    # ── Cria tabelas ──────────────────────────────────────────────────────────
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'ADMIN',
            active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            created_by INTEGER
        );
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT NOT NULL UNIQUE,
            titulo TEXT NOT NULL,
            autor TEXT NOT NULL,
            editora TEXT NOT NULL DEFAULT '',
            ano TEXT NOT NULL DEFAULT '',
            genero TEXT NOT NULL DEFAULT '',
            tema_livre TEXT NOT NULL DEFAULT '',
            observacoes TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            updated_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            created_by INTEGER
        );
        CREATE TABLE IF NOT EXISTS exemplares (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL REFERENCES books(id),
            codigo_exemplar TEXT NOT NULL UNIQUE,
            status TEXT NOT NULL DEFAULT 'Disponível',
            created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            updated_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS borrowers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT NOT NULL DEFAULT '',
            whatsapp TEXT NOT NULL DEFAULT '',
            telefone TEXT NOT NULL DEFAULT '',
            data_cadastro TEXT NOT NULL DEFAULT (date('now','localtime')),
            active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS loans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exemplar_id INTEGER NOT NULL REFERENCES exemplares(id),
            borrower_id INTEGER NOT NULL REFERENCES borrowers(id),
            admin_id INTEGER,
            data_retirada TEXT NOT NULL,
            data_prevista_devolucao TEXT NOT NULL,
            data_devolucao TEXT,
            status TEXT NOT NULL DEFAULT 'ativo',
            created_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS baixas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exemplar_id INTEGER NOT NULL REFERENCES exemplares(id),
            motivo TEXT NOT NULL,
            observacao TEXT NOT NULL DEFAULT '',
            data TEXT NOT NULL,
            responsavel_id INTEGER,
            created_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            user_id INTEGER,
            username TEXT NOT NULL DEFAULT '',
            action TEXT NOT NULL,
            details TEXT NOT NULL DEFAULT '',
            module TEXT NOT NULL DEFAULT ''
        );
    """)
    conn.commit()

    # ── Usuário admin ─────────────────────────────────────────────────────────
    existing_admin = conn.execute("SELECT id FROM users WHERE username='admin'").fetchone()
    if not existing_admin:
        pwd_hash = bcrypt.hashpw(b"admin123", bcrypt.gensalt()).decode()
        conn.execute(
            "INSERT INTO users (username,password_hash,full_name,role) VALUES (?,?,?,?)",
            ("admin", pwd_hash, "Administrador Master", "ADMIN_MASTER")
        )
        conn.commit()
        print("Usuário admin criado.")

    admin_id = conn.execute("SELECT id FROM users WHERE username='admin'").fetchone()[0]

    # ── Obras ─────────────────────────────────────────────────────────────────
    existing_books = conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]
    if existing_books > 0 and not force:
        print(f"Banco já tem {existing_books} obras. Use --force para recriar tudo.")
        conn.close(); return

    print("Inserindo obras e exemplares...")
    book_ids = []
    for i, (titulo, autor, editora, ano, genero, tema) in enumerate(OBRAS, 1):
        cod = str(i).zfill(4)
        cur = conn.execute(
            "INSERT OR IGNORE INTO books (codigo,titulo,autor,editora,ano,genero,tema_livre,created_by) VALUES (?,?,?,?,?,?,?,?)",
            (cod, titulo, autor, editora, ano, genero, tema, admin_id)
        )
        if cur.lastrowid:
            bid = cur.lastrowid
        else:
            bid = conn.execute("SELECT id FROM books WHERE codigo=?", (cod,)).fetchone()[0]
        book_ids.append((bid, cod))

        # 1 a 3 exemplares por obra
        n_ex = conn.execute("SELECT COUNT(*) FROM exemplares WHERE book_id=?", (bid,)).fetchone()[0]
        qtd  = random.choices([1, 2, 3], weights=[45, 40, 15])[0]
        for n in range(n_ex + 1, n_ex + qtd + 1):
            conn.execute(
                "INSERT OR IGNORE INTO exemplares (book_id,codigo_exemplar,status) VALUES (?,?,?)",
                (bid, f"{cod}-{str(n).zfill(2)}", "Disponível")
            )
    conn.commit()

    total_ex = conn.execute("SELECT COUNT(*) FROM exemplares").fetchone()[0]
    print(f"  {len(book_ids)} obras | {total_ex} exemplares")

    # ── Membros ───────────────────────────────────────────────────────────────
    existing_members = conn.execute("SELECT COUNT(*) FROM borrowers").fetchone()[0]
    if existing_members == 0 or force:
        print("Inserindo membros...")
        borrower_ids = []
        for nome in NOMES:
            dt = (date.today() - timedelta(days=random.randint(30, 730))).isoformat()
            cur = conn.execute(
                "INSERT INTO borrowers (nome,email,whatsapp,telefone,data_cadastro) VALUES (?,?,?,?,?)",
                (nome, email(nome), wpp(), tel() if random.random() > 0.25 else "", dt)
            )
            borrower_ids.append(cur.lastrowid)
        conn.commit()
        print(f"  {len(borrower_ids)} membros")
    else:
        borrower_ids = [r[0] for r in conn.execute("SELECT id FROM borrowers WHERE active=1").fetchall()]

    # ── Empréstimos ───────────────────────────────────────────────────────────
    existing_loans = conn.execute("SELECT COUNT(*) FROM loans").fetchone()[0]
    if existing_loans > 0 and not force:
        print(f"Empréstimos já existem ({existing_loans}). Pulando.")
        conn.close(); _show_summary(DB_PATH); return

    print("Inserindo empréstimos...")
    today = date.today()

    # Todos os exemplares disponíveis
    todos_ex = [r[0] for r in conn.execute("SELECT id FROM exemplares").fetchall()]
    random.shuffle(todos_ex)

    usados_b  = set()   # borrower com empréstimo ativo
    usados_ex = set()   # exemplar emprestado

    n_devolvidos = n_ativos = n_atrasados = 0

    # 1. DEVOLVIDOS — histórico rico (primeiros 100 exemplares, qualquer membro)
    for ex_id in todos_ex[:80]:
        for _ in range(random.randint(0, 2)):   # 0-2 devoluções por exemplar
            borrower_id = random.choice(borrower_ids)
            dias = random.randint(20, 400)
            ret  = today - timedelta(days=dias)
            prev = ret + timedelta(days=7)
            dev  = ret + timedelta(days=random.randint(1, 18))
            conn.execute(
                "INSERT INTO loans (exemplar_id,borrower_id,admin_id,data_retirada,data_prevista_devolucao,data_devolucao,status) VALUES (?,?,?,?,?,?,?)",
                (ex_id, borrower_id, admin_id, ret.isoformat(), prev.isoformat(), dev.isoformat(), "devolvido")
            )
            n_devolvidos += 1

    # 2. ATIVOS NO PRAZO — 25 empréstimos ativos (retirados 1-5 dias atrás)
    for ex_id in todos_ex[80:110]:
        if ex_id in usados_ex: continue
        candidatos = [b for b in borrower_ids if b not in usados_b]
        if not candidatos: break
        b_id = random.choice(candidatos)
        dias = random.randint(1, 5)
        ret  = today - timedelta(days=dias)
        prev = ret + timedelta(days=7)
        conn.execute(
            "INSERT INTO loans (exemplar_id,borrower_id,admin_id,data_retirada,data_prevista_devolucao,status) VALUES (?,?,?,?,?,?)",
            (ex_id, b_id, admin_id, ret.isoformat(), prev.isoformat(), "ativo")
        )
        conn.execute("UPDATE exemplares SET status='Emprestado' WHERE id=?", (ex_id,))
        usados_b.add(b_id); usados_ex.add(ex_id); n_ativos += 1

    # 3. ATRASADOS — 15 empréstimos vencidos (retirados 10-50 dias atrás)
    for ex_id in todos_ex[110:130]:
        if ex_id in usados_ex: continue
        candidatos = [b for b in borrower_ids if b not in usados_b]
        if not candidatos: break
        b_id = random.choice(candidatos)
        dias = random.randint(10, 50)    # já passou os 7 dias
        ret  = today - timedelta(days=dias)
        prev = ret + timedelta(days=7)
        conn.execute(
            "INSERT INTO loans (exemplar_id,borrower_id,admin_id,data_retirada,data_prevista_devolucao,status) VALUES (?,?,?,?,?,?)",
            (ex_id, b_id, admin_id, ret.isoformat(), prev.isoformat(), "ativo")
        )
        conn.execute("UPDATE exemplares SET status='Emprestado' WHERE id=?", (ex_id,))
        usados_b.add(b_id); usados_ex.add(ex_id); n_atrasados += 1

    # 4. DANIFICADOS / PERDIDOS — 5 exemplares
    for ex_id in todos_ex[130:135]:
        if ex_id in usados_ex:
            continue
        motivo = random.choice(["Danificado", "Perdido", "Danificado"])
        conn.execute("UPDATE exemplares SET status=? WHERE id=?", (motivo, ex_id))
        conn.execute(
            "INSERT INTO baixas (exemplar_id,motivo,observacao,data,responsavel_id) VALUES (?,?,?,?,?)",
            (ex_id, motivo, "Identificado em conferência do acervo.",
             (today - timedelta(days=random.randint(5,90))).isoformat(), admin_id)
        )

    conn.commit()
    conn.close()

    print(f"  {n_devolvidos} devolvidos | {n_ativos} ativos no prazo | {n_atrasados} atrasados")
    _show_summary(DB_PATH)


def _show_summary(db_path):
    c = sqlite3.connect(str(db_path))
    today = date.today().isoformat()

    n_obras   = c.execute("SELECT COUNT(*) FROM books").fetchone()[0]
    n_ex      = c.execute("SELECT COUNT(*) FROM exemplares").fetchone()[0]
    n_disp    = c.execute("SELECT COUNT(*) FROM exemplares WHERE status='Disponível'").fetchone()[0]
    n_emp     = c.execute("SELECT COUNT(*) FROM exemplares WHERE status='Emprestado'").fetchone()[0]
    n_danos   = c.execute("SELECT COUNT(*) FROM exemplares WHERE status IN ('Danificado','Perdido')").fetchone()[0]
    n_membros = c.execute("SELECT COUNT(*) FROM borrowers").fetchone()[0]
    n_ativos  = c.execute("SELECT COUNT(*) FROM loans WHERE status='ativo'").fetchone()[0]
    n_atraso  = c.execute("SELECT COUNT(*) FROM loans WHERE status='ativo' AND data_prevista_devolucao < ?", (today,)).fetchone()[0]
    n_devol   = c.execute("SELECT COUNT(*) FROM loans WHERE status='devolvido'").fetchone()[0]
    c.close()

    sep = "=" * 55
    print()
    print(sep)
    print("  BANCO POPULADO COM SUCESSO!")
    print(sep)
    print("  Obras:                  ", n_obras)
    print("  Exemplares:             ", n_ex)
    print("  Disponiveis:            ", n_disp)
    print("  Emprestados:            ", n_emp)
    print("  Danificados/Perdidos:   ", n_danos)
    print("  Membros:                ", n_membros)
    print("  Emprestimos ativos:     ", n_ativos)
    print("  Em atraso:              ", n_atraso)
    print("  Devolvidos:             ", n_devol)
    print()
    print("  Acesse com: admin / admin123")
    print(sep)


if __name__ == "__main__":
    main()
