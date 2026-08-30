def transformar_acoes(conexao, caminho_sql: str) -> None:
    with open(caminho_sql, encoding="utf-8") as arquivo: # Abre um arquivo de sql
        script = arquivo.read()
    with conexao.cursor() as cursor:
        cursor.execute(script) # executa o SQL
    conexao.commit()