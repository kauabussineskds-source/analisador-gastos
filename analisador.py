"""Analisador de gastos pessoais a partir de um arquivo CSV.

Lê lançamentos (data, descricao, categoria, valor), calcula totais por
categoria e por mês, detecta gastos fora do padrão e gera um relatório.
"""

import argparse
import csv
import statistics
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path


@dataclass(frozen=True)
class Lancamento:
    data: date
    descricao: str
    categoria: str
    valor: Decimal


def ler_csv(caminho: Path) -> tuple[list[Lancamento], list[str]]:
    """Lê o CSV e devolve (lançamentos válidos, mensagens de linhas ignoradas)."""
    lancamentos, erros = [], []
    with open(caminho, newline="", encoding="utf-8") as arquivo:
        for num, linha in enumerate(csv.DictReader(arquivo), start=2):
            try:
                valor = Decimal(linha["valor"].replace(",", "."))
                if valor <= 0:
                    raise ValueError("valor deve ser positivo")
                lancamentos.append(
                    Lancamento(
                        data=date.fromisoformat(linha["data"].strip()),
                        descricao=linha["descricao"].strip(),
                        categoria=linha["categoria"].strip().lower() or "outros",
                        valor=valor,
                    )
                )
            except InvalidOperation:
                erros.append(f"linha {num} ignorada: valor '{linha.get('valor')}' não é um número")
            except (KeyError, ValueError, AttributeError) as erro:
                erros.append(f"linha {num} ignorada: {erro}")
    return lancamentos, erros


def total_por_categoria(lancamentos: list[Lancamento]) -> dict[str, Decimal]:
    totais: dict[str, Decimal] = defaultdict(Decimal)
    for l in lancamentos:
        totais[l.categoria] += l.valor
    return dict(sorted(totais.items(), key=lambda item: item[1], reverse=True))


def total_por_mes(lancamentos: list[Lancamento]) -> dict[str, Decimal]:
    totais: dict[str, Decimal] = defaultdict(Decimal)
    for l in lancamentos:
        totais[l.data.strftime("%Y-%m")] += l.valor
    return dict(sorted(totais.items()))


def gastos_atipicos(lancamentos: list[Lancamento], fator: float = 2.0) -> list[Lancamento]:
    """Gastos acima de média + fator * desvio padrão da própria categoria."""
    por_categoria: dict[str, list[Lancamento]] = defaultdict(list)
    for l in lancamentos:
        por_categoria[l.categoria].append(l)
    atipicos = []
    for itens in por_categoria.values():
        if len(itens) < 3:
            continue
        valores = [float(i.valor) for i in itens]
        limite = statistics.mean(valores) + fator * statistics.stdev(valores)
        atipicos.extend(i for i in itens if float(i.valor) > limite)
    return sorted(atipicos, key=lambda l: l.data)


def barra(valor: Decimal, maximo: Decimal, largura: int = 30) -> str:
    return "#" * (int(valor / maximo * largura) if maximo else 0)


def gerar_relatorio(lancamentos: list[Lancamento]) -> str:
    if not lancamentos:
        return "Nenhum lançamento válido encontrado."
    total = sum((l.valor for l in lancamentos), Decimal())
    cats = total_por_categoria(lancamentos)
    meses = total_por_mes(lancamentos)
    maior = max(cats.values())

    linhas = ["=== RELATÓRIO DE GASTOS ===", f"Lançamentos: {len(lancamentos)}", f"Total: R$ {total:.2f}", ""]
    linhas.append("--- Por categoria ---")
    for cat, valor in cats.items():
        pct = valor / total * 100
        linhas.append(f"{cat:<14} R$ {valor:>9.2f} {pct:5.1f}% {barra(valor, maior)}")
    linhas += ["", "--- Por mês ---"]
    linhas += [f"{mes}  R$ {valor:>9.2f}" for mes, valor in meses.items()]
    if len(meses) > 1:
        linhas.append(f"Média mensal: R$ {total / len(meses):.2f}")
    atipicos = gastos_atipicos(lancamentos)
    if atipicos:
        linhas += ["", "--- Gastos fora do padrão ---"]
        linhas += [f"{l.data}  {l.descricao} ({l.categoria}): R$ {l.valor:.2f}" for l in atipicos]
    return "\n".join(linhas)


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="Gera um relatório de gastos a partir de um CSV.")
    parser.add_argument("arquivo", type=Path, help="CSV com colunas data,descricao,categoria,valor")
    parser.add_argument("-o", "--saida", type=Path, help="salva o relatório em um arquivo .txt")
    args = parser.parse_args(argv)

    lancamentos, erros = ler_csv(args.arquivo)
    relatorio = gerar_relatorio(lancamentos)
    print(relatorio)
    for erro in erros:
        print(f"[aviso] {erro}")
    if args.saida:
        args.saida.write_text(relatorio, encoding="utf-8")
        print(f"\nRelatório salvo em {args.saida}")


if __name__ == "__main__":
    main()
