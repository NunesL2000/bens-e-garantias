# Inventário doméstico

Versão inicial em desenvolvimento.

Aplicativo local de linha de comando para registrar objeto, valor e vencimento da garantia.

Requisito: Python 3.13, sem bibliotecas externas. Na pasta do projeto:

```sh
python app.py --arquivo amostra.json adicionar "Mesa" "500" "2027-12-24"
python app.py --arquivo amostra.json listar
python app.py --arquivo amostra.json excluir 1
python teste.py
```

Os dados são gravados em `dados.json` na pasta atual. Use `--arquivo caminho.json` antes da ação para escolher outro arquivo. Os números exibidos identificam posições e mudam após exclusões.

Limites: uso individual e offline, sem sincronização, notificações automáticas ou concorrência; faça cópias do JSON. Datas usam AAAA-MM-DD. Execute o teste na pasta do projeto; ele usa apenas dados fictícios temporários.

## Evidência de teste

A suíte e o roteiro com Python 3.13.3 em Windows verificaram garantias, exclusão, histórico incompatível, temporário alheio, total com centavos e preservação de uma fração de centavo antiga.

## Pendências e privacidade

Informe objeto, valor e data de garantia. Use ponto decimal, no máximo duas casas e teto de 9999999999,99 por item novo. Valores legados finitos e não negativos permanecem legíveis acima do teto e com fração adicional. O arredondamento ocorre na exibição do total. Os índices exibidos são posições do arquivo e podem mudar após excluir. Interrupção, gravação simultânea e outros sistemas seguem sem ensaio.

## Contribuição e licença

Use nomes de itens, valores e caminhos fictícios. Consulte a [licença MIT](LICENSE).
