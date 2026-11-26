from mongo_cursos.conexao import obter_banco
from mongo_cursos import repositorio

db = obter_banco()


def escolher_aluno():
    alunos = list(db.alunos.find())
    for i, aluno in enumerate(alunos):
        print(i, "-", aluno["nome"])
    n = int(input("Numero do aluno: "))
    return alunos[n]


def escolher_curso():
    cursos = list(db.cursos.find())
    for i, curso in enumerate(cursos):
        print(i, "-", curso["titulo"], "| vagas:", curso["vagas"])
    n = int(input("Numero do curso: "))
    return cursos[n]


def escolher_matricula():
    matriculas = list(db.matriculas.find())
    for i, m in enumerate(matriculas):
        aluno = db.alunos.find_one({"_id": m["aluno_id"]})
        curso = db.cursos.find_one({"_id": m["curso_id"]})
        print(i, "-", aluno["nome"], "|", curso["titulo"], "|", m["progresso"], "%")
    n = int(input("Numero da matricula: "))
    return matriculas[n]


def menu():
    while True:
        print()
        print("===== APRENDA+ =====")
        print("1 - Buscar cursos")
        print("2 - Matricular aluno")
        print("3 - Atualizar progresso")
        print("4 - Avaliar curso")
        print("5 - Relatorio: cursos por categoria")
        print("6 - Relatorio: cursos mais bem avaliados")
        print("7 - Relatorio: conclusao por categoria")
        print("0 - Sair")
        opcao = input("Escolha: ")

        if opcao == "1":
            categoria = input("Categoria (enter para todas): ")
            preco = input("Preco maximo (enter para qualquer): ")
            tag = input("Tag (enter para qualquer): ")
            if preco:
                preco = float(preco)
            cursos = repositorio.buscar_cursos(categoria, preco, tag)
            for c in cursos:
                print(c["titulo"], "-", c["categoria"], "- R$", c["preco"])

        elif opcao == "2":
            aluno = escolher_aluno()
            curso = escolher_curso()
            repositorio.matricular(aluno["_id"], curso["_id"])

        elif opcao == "3":
            m = escolher_matricula()
            progresso = int(input("Novo progresso (0 a 100): "))
            repositorio.atualizar_progresso(m["_id"], progresso)
            print("Progresso atualizado!")

        elif opcao == "4":
            m = escolher_matricula()
            nota = int(input("Nota (1 a 5): "))
            repositorio.avaliar(m["_id"], nota)

        elif opcao == "5":
            for r in repositorio.relatorio_por_categoria():
                print(r["_id"], "- cursos:", r["total_cursos"], "- preco medio: R$", round(r["preco_medio"], 2))

        elif opcao == "6":
            for r in repositorio.relatorio_melhores_cursos():
                print(r["curso"]["titulo"], "- nota media:", round(r["media"], 1))

        elif opcao == "7":
            for r in repositorio.relatorio_conclusao():
                print(r["_id"], "- matriculas:", r["matriculas"], "- concluidas:", r["concluidas"])

        elif opcao == "0":
            break

        else:
            print("Opcao invalida")


menu()
