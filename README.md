# nosql-lab - Catálogo Aprenda+ com MongoDB

Catálogo de cursos da Aprenda+ feito com MongoDB, Python e PyMongo.

## Arquivos

- `mongo_cursos/conexao.py` - função `obter_banco()` que conecta no MongoDB
- `mongo_cursos/validacao.py` - cria a coleção `cursos` com validação e testa um preço negativo
- `mongo_cursos/seed.py` - popula o banco com 30 cursos, 10 alunos e 30 matrículas
- `mongo_cursos/repositorio.py` - funções de busca, inserção, atualização, remoção e relatórios
- `mongo_cursos/main.py` - menu no terminal

## Como executar

1. Instalar a biblioteca:

```
pip install -r requirements.txt
```

2. Configurar as variáveis de ambiente com o endereço do banco (se não configurar, usa `mongodb://localhost:27017` e o banco `aprenda_mais`):

Linux/Mac:
```
export MONGO_URI="mongodb+srv://usuario:senha@cluster.mongodb.net/"
export MONGO_DB="aprenda_mais"
```

Windows (PowerShell):
```
$env:MONGO_URI="mongodb+srv://usuario:senha@cluster.mongodb.net/"
$env:MONGO_DB="aprenda_mais"
```

3. Rodar na pasta `nosql-lab`:

```
python -m mongo_cursos.seed
python -m mongo_cursos.validacao
python -m mongo_cursos.main
```

O `seed` apaga os dados antigos antes de inserir os novos, então rodar ele mais de uma vez não duplica nada.

## Modelagem

Usei três coleções: `cursos`, `alunos` e `matriculas`.

**Módulos e instrutor dentro do curso (embutidos):** quando alguém abre a página de um curso, precisa ver os módulos e o instrutor juntos. Deixando tudo no mesmo documento, dá para pegar o curso inteiro com uma consulta só, sem precisar de joins como no banco relacional. Os módulos não crescem muito (mesmo um curso com 20 módulos fica pequeno), então não tem risco de chegar no limite de 16 MB por documento. Também fica fácil cada curso ter uma quantidade diferente de módulos.

**Matrículas em uma coleção separada (com referência):** cada matrícula guarda o `aluno_id` e o `curso_id`. Fiz assim porque um curso pode ter muitas matrículas e esse número só aumenta com o tempo. Se ficassem dentro do curso, o documento ia crescer até poder passar dos 16 MB. Além disso, as matrículas são atualizadas toda hora (progresso, nota) e precisam ser consultadas tanto pelo curso quanto pelo aluno.

**Alunos em uma coleção separada:** o aluno existe sozinho, sem depender de curso, e o e-mail tem que ser único (criei um índice único no campo `email`).

## Regras

- A coleção `cursos` tem validação: `titulo`, `categoria`, `preco`, `vagas` e `modulos` são obrigatórios, `preco` e `vagas` não podem ser negativos e `modulos` tem que ser uma lista. O arquivo `validacao.py` tenta inserir um curso com preço -10 e o MongoDB rejeita.
- Antes de matricular, o código verifica se o aluno já está no curso e se o curso ainda tem vagas. Quando a matrícula é feita, a quantidade de vagas diminui 1.
- Quando o progresso chega a 100, a matrícula fica com `concluida: true`, e só depois disso o aluno pode dar nota de 1 a 5.

## Relatórios

1. Quantidade de cursos e preço médio por categoria
2. Os 5 cursos com melhor nota média
3. Quantidade de matrículas e de concluídas por categoria

## Quando embutir as matrículas dentro do curso seria um erro?

Seria um erro quando o curso pode ter muitas matrículas, sem um limite, que é o caso da Aprenda+. Cada matrícula nova aumentaria o documento do curso, e um curso popular poderia chegar no limite de 16 MB do MongoDB. Antes disso, o documento já ficaria pesado, porque toda vez que alguém abrisse a página do curso viriam junto todas as matrículas, que não são usadas na página.

Também ficaria ruim para atualizar o progresso e a nota, porque tudo seria feito dentro de uma lista enorme no mesmo documento. E para ver os cursos de um aluno, seria preciso procurar dentro de todos os cursos.

Embutir só faria sentido se fossem poucas matrículas e com limite fixo, como uma turma pequena que não cresce.

## Referências

- MONGODB INC. MongoDB PyMongo Documentation. Disponível em: https://www.mongodb.com/docs/languages/python/pymongo-driver/current/. Acesso em: 21 nov. 2026.
- SADALAGE, Pramod J.; FOWLER, Martin. NoSQL Essencial: um guia conciso para o mundo emergente da persistência poliglota. São Paulo: Novatec, 2013.
