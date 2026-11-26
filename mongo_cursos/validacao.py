from mongo_cursos.conexao import obter_banco

validador = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["titulo", "categoria", "preco", "vagas", "modulos"],
        "properties": {
            "titulo": {"bsonType": "string"},
            "categoria": {"bsonType": "string"},
            "preco": {"bsonType": ["double", "int"], "minimum": 0},
            "vagas": {"bsonType": "int", "minimum": 0},
            "modulos": {"bsonType": "array"},
        },
    }
}


def criar_colecao_cursos():
    db = obter_banco()
    if "cursos" in db.list_collection_names():
        db.command("collMod", "cursos", validator=validador)
    else:
        db.create_collection("cursos", validator=validador)


def testar_preco_negativo():
    db = obter_banco()
    curso = {
        "titulo": "Curso Teste",
        "categoria": "Teste",
        "preco": -10.0,
        "vagas": 5,
        "modulos": [],
    }
    try:
        db.cursos.insert_one(curso)
        print("O curso foi inserido (a validacao nao funcionou)")
    except Exception as e:
        print("Curso com preco negativo foi rejeitado!")
        print(e)


if __name__ == "__main__":
    criar_colecao_cursos()
    testar_preco_negativo()
