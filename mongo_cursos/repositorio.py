from datetime import datetime
from bson import ObjectId

from mongo_cursos.conexao import obter_banco

db = obter_banco()


def buscar_cursos(categoria=None, preco_max=None, tag=None):
    filtro = {}
    if categoria:
        filtro["categoria"] = categoria
    if preco_max:
        filtro["preco"] = {"$lte": preco_max}
    if tag:
        filtro["tags"] = tag
    return list(db.cursos.find(filtro, {"modulos": 0}))


def adicionar_modulo(curso_id, modulo):
    db.cursos.update_one({"_id": ObjectId(curso_id)}, {"$push": {"modulos": modulo}})


def matricular(aluno_id, curso_id):
    aluno_id = ObjectId(aluno_id)
    curso_id = ObjectId(curso_id)

    ja_existe = db.matriculas.find_one({"aluno_id": aluno_id, "curso_id": curso_id})
    if ja_existe:
        print("Esse aluno ja esta matriculado nesse curso")
        return

    curso = db.cursos.find_one({"_id": curso_id})
    if curso["vagas"] <= 0:
        print("Esse curso nao tem mais vagas")
        return

    db.matriculas.insert_one({
        "aluno_id": aluno_id,
        "curso_id": curso_id,
        "data": datetime.now(),
        "progresso": 0,
        "concluida": False,
    })
    db.cursos.update_one({"_id": curso_id}, {"$inc": {"vagas": -1}})
    print("Matricula feita!")


def atualizar_progresso(matricula_id, progresso):
    concluida = progresso >= 100
    db.matriculas.update_one(
        {"_id": ObjectId(matricula_id)},
        {"$set": {"progresso": progresso, "concluida": concluida}},
    )


def avaliar(matricula_id, nota):
    matricula = db.matriculas.find_one({"_id": ObjectId(matricula_id)})
    if not matricula["concluida"]:
        print("So pode avaliar depois de concluir o curso")
        return
    if nota < 1 or nota > 5:
        print("A nota tem que ser de 1 a 5")
        return
    db.matriculas.update_one({"_id": ObjectId(matricula_id)}, {"$set": {"nota": nota}})
    print("Avaliacao salva!")


def remover_aluno(aluno_id):
    db.matriculas.delete_many({"aluno_id": ObjectId(aluno_id)})
    db.alunos.delete_one({"_id": ObjectId(aluno_id)})


def relatorio_por_categoria():
    return list(db.cursos.aggregate([
        {"$group": {"_id": "$categoria", "total_cursos": {"$sum": 1}, "preco_medio": {"$avg": "$preco"}}},
        {"$sort": {"_id": 1}},
    ]))


def relatorio_melhores_cursos():
    return list(db.matriculas.aggregate([
        {"$match": {"nota": {"$exists": True}}},
        {"$group": {"_id": "$curso_id", "media": {"$avg": "$nota"}}},
        {"$lookup": {"from": "cursos", "localField": "_id", "foreignField": "_id", "as": "curso"}},
        {"$unwind": "$curso"},
        {"$sort": {"media": -1}},
        {"$limit": 5},
    ]))


def relatorio_conclusao():
    return list(db.matriculas.aggregate([
        {"$lookup": {"from": "cursos", "localField": "curso_id", "foreignField": "_id", "as": "curso"}},
        {"$unwind": "$curso"},
        {"$group": {
            "_id": "$curso.categoria",
            "matriculas": {"$sum": 1},
            "concluidas": {"$sum": {"$cond": ["$concluida", 1, 0]}},
        }},
    ]))
