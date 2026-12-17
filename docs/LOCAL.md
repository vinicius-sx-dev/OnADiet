# OnADiet

Protótipo de pré-avaliação. Use dados sintéticos.

1. Instale as dependências com `python -m pip install -r requirements.txt`.
2. Defina `DATABASE_URL` para um PostgreSQL de desenvolvimento.
3. Aplique `psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f db/001_initial.sql -f db/002_sessions.sql` em um banco novo. Se a primeira migração já foi aplicada, execute apenas a segunda.
4. Gere uma sessão local com `python scripts/create_dev_session.py`. O comando imprime um token de uma hora. Mantenha o token privado.
5. Execute `python -m uvicorn onadiet.api:app`. Abra `/docs` e use o token em **Authorize**.

`POST /assessments` grava um novo retrato completo, inclusive se for parcial. Campos omitidos ficam desconhecidos. Envie as respostas que deseja preservar novamente ao editar. `GET /assessments` lista até 50 revisões da conta e aceita `before` para paginação.

A triagem inicial encaminha casos completos para revisão. Ela não autoriza a geração de planos. A sessão local existe para testar os endpoints protegidos. Cadastro e login públicos ainda serão integrados.
