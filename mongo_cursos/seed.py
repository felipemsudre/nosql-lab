import random
from datetime import datetime

from mongo_cursos.conexao import obter_banco
from mongo_cursos.validacao import criar_colecao_cursos

categorias = {
    "Dados": ["Python para Analise de Dados", "SQL do Zero", "Power BI", "Estatistica", "Machine Learning", "Excel Avancado"],
    "Programacao": ["Logica de Programacao", "JavaScript", "Java", "Git e GitHub", "APIs com FastAPI", "Testes"],
    "Design": ["Figma", "UX", "Design de Interfaces", "Tipografia", "Photoshop", "Identidade Visual"],
    "Marketing": ["Trafego Pago", "Copywriting", "Marketing de Conteudo", "SEO", "Redes Sociais", "Email Marketing"],
    "Negocios": ["Gestao de Projetos", "Financas Pessoais", "Empreendedorismo", "Lideranca", "Negociacao", "Atendimento"],
}

tags = ["iniciante", "intermediario", "avancado", "pratico", "certificado", "online"]
instrutores = ["Ana Lima", "Bruno Souza", "Carla Mendes", "Diego Rocha"]
nomes = ["Alexandre", "Beatriz", "Caio", "Daniela", "Eduardo", "Fernanda", "Gabriel", "Helena", "Igor", "Juliana"]


def popular():
    db = obter_banco()
    criar_colecao_cursos()

    db.cursos.delete_many({})
    db.alunos.delete_many({})
    db.matriculas.delete_many({})

    cursos = []
    for categoria in categorias:
        for titulo in categorias[categoria]:
            modulos = []
            for i in range(1, random.randint(3, 6) + 1):
                modulos.append({"ordem": i, "titulo": "Modulo " + str(i), "aulas": ["Aula 1", "Aula 2"]})
            instrutor = random.choice(instrutores)
            cursos.append({
                "titulo": titulo,
                "categoria": categoria,
                "carga_horaria": random.choice([10, 20, 30, 40]),
                "preco": round(random.uniform(50, 400), 2),
                "vagas": random.randint(10, 30),
                "tags": random.sample(tags, 2),
                "instrutor": {"nome": instrutor, "email": instrutor.split()[0].lower() + "@aprendamais.com"},
                "modulos": modulos,
            })
    db.cursos.insert_many(cursos)

    alunos = []
    for nome in nomes:
        alunos.append({
            "nome": nome,
            "email": nome.lower() + "@email.com",
            "data_cadastro": datetime.now(),
        })
    db.alunos.insert_many(alunos)
    db.alunos.create_index("email", unique=True)

    lista_cursos = list(db.cursos.find())
    lista_alunos = list(db.alunos.find())

    matriculas = []
    usados = []
    while len(matriculas) < 30:
        aluno = random.choice(lista_alunos)
        curso = random.choice(lista_cursos)
        par = (aluno["_id"], curso["_id"])
        if par in usados:
            continue
        usados.append(par)

        progresso = random.choice([0, 25, 50, 75, 100])
        matricula = {
            "aluno_id": aluno["_id"],
            "curso_id": curso["_id"],
            "data": datetime.now(),
            "progresso": progresso,
            "concluida": progresso == 100,
        }
        if progresso == 100:
            matricula["nota"] = random.randint(1, 5)
        matriculas.append(matricula)
        db.cursos.update_one({"_id": curso["_id"]}, {"$inc": {"vagas": -1}})
    db.matriculas.insert_many(matriculas)

    print("Banco populado!")
    print("Cursos:", db.cursos.count_documents({}))
    print("Alunos:", db.alunos.count_documents({}))
    print("Matriculas:", db.matriculas.count_documents({}))


if __name__ == "__main__":
    popular()
