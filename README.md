# Analisador de Gastos Pessoais

Script em Python que lê um extrato de gastos em **CSV** e gera um relatório com estatísticas.

## Funcionalidades
- Leitura e validação de CSV (linhas inválidas são ignoradas com aviso)
- Total por categoria com percentual e gráfico de barras em texto
- Total e média por mês
- Detecção de gastos fora do padrão (média + 2 desvios padrão por categoria)
- Exportação do relatório para `.txt`
- Uso de `Decimal` para evitar erros de arredondamento com dinheiro

## Tecnologias
Python 3.10+ · `csv` · `statistics` · `decimal` · `dataclasses` · `unittest` — sem dependências externas.

## Como usar
```bash
python analisador.py exemplo_gastos.csv
python analisador.py exemplo_gastos.csv -o relatorio.txt
```

Formato do CSV:
```csv
data,descricao,categoria,valor
2026-10-02,Mercado,alimentacao,152.30
```

## Testes
```bash
python -m unittest -v
```

## Próximos passos
- Versão com `pandas` e gráficos em `matplotlib`
- Importação de extratos bancários (OFX)
