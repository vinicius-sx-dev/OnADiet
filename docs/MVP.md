# OnADiet MVP

1. Conta protegida e questionário editável, com histórico e dados desconhecidos explícitos.
2. Triagem bloqueia casos fora do escopo e dados essenciais incompletos.
3. Ingrediente incompatível ou alergênico desconhecido bloqueia a proposta.
4. Totais diários recalculados no servidor e submetidos a limites profissionais versionados. A regressão de 500 kcal deve ser rejeitada.
5. Semana integra alimentação, corrida, força e recuperação com a disponibilidade do usuário.
6. Receitas têm preparo e nutrientes rastreáveis. Exercícios têm instruções, parâmetros e demonstração revisada.
7. IA sugere apenas IDs permitidos. Dados inventados e respostas inválidas são rejeitados. Explicações refletem motivos verificáveis.
8. Publicação exige revisão profissional da versão exata. Nutricionista e médicos avaliam os resultados antes do lançamento. Profissional de educação física revisa os treinos.
9. Acompanhamento coleta dificuldades e sintomas. Mudanças críticas suspendem recomendações afetadas.
10. Testes comprovam isolamento, auditoria, direitos de dados, restauração e contenção de falhas do provedor.

## Ordem de implementação

PostgreSQL e FastAPI → identidade e questionário → catálogos e triagem → motor de restrições → adaptador de IA assíncrono → revisão e acompanhamento → mobile Expo e painel React → piloto. Inicialmente, usar somente dados sintéticos.
