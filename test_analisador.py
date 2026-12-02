import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

from analisador import (
    Lancamento,
    gastos_atipicos,
    gerar_relatorio,
    ler_csv,
    total_por_categoria,
    total_por_mes,
)


def lanc(dia, cat, valor, mes=1):
    return Lancamento(date(2026, mes, dia), "x", cat, Decimal(str(valor)))


class TestAnalisador(unittest.TestCase):
    def test_total_por_categoria_ordenado(self):
        dados = [lanc(1, "a", 10), lanc(2, "b", 50), lanc(3, "a", 15)]
        self.assertEqual(list(total_por_categoria(dados).items()), [("b", Decimal("50")), ("a", Decimal("25"))])

    def test_total_por_mes(self):
        dados = [lanc(1, "a", 10, mes=1), lanc(1, "a", 5, mes=2), lanc(9, "a", 5, mes=2)]
        self.assertEqual(total_por_mes(dados), {"2026-01": Decimal("10"), "2026-02": Decimal("10")})

    def test_gasto_atipico(self):
        dados = [lanc(d, "lazer", 10) for d in range(1, 10)] + [lanc(20, "lazer", 200)]
        self.assertEqual([l.valor for l in gastos_atipicos(dados)], [Decimal("200")])

    def test_ler_csv_ignora_linhas_invalidas(self):
        conteudo = "data,descricao,categoria,valor\n2026-01-01,A,x,10,50\n2026-13-01,B,x,5\n2026-01-02,C,x,-3\n2026-01-03,D,x,\"7,25\"\n"
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "g.csv"
            caminho.write_text(conteudo, encoding="utf-8")
            lancamentos, erros = ler_csv(caminho)
        self.assertEqual([l.descricao for l in lancamentos], ["A", "D"])
        self.assertEqual(lancamentos[1].valor, Decimal("7.25"))
        self.assertEqual(len(erros), 2)

    def test_relatorio_vazio(self):
        self.assertIn("Nenhum", gerar_relatorio([]))

    def test_relatorio_contem_total(self):
        self.assertIn("R$ 30.00", gerar_relatorio([lanc(1, "a", 10), lanc(2, "b", 20)]))


if __name__ == "__main__":
    unittest.main()
