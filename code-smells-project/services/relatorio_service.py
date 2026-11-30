from config.constants import DISCOUNT_TIERS


def calcular_desconto(faturamento):
    for limite, percentual in DISCOUNT_TIERS:
        if faturamento > limite:
            return faturamento * percentual
    return 0


def montar_relatorio_vendas(estatisticas):
    faturamento = estatisticas["faturamento"]
    total_pedidos = estatisticas["total_pedidos"]
    desconto = calcular_desconto(faturamento)
    return {
        "total_pedidos": total_pedidos,
        "faturamento_bruto": round(faturamento, 2),
        "desconto_aplicavel": round(desconto, 2),
        "faturamento_liquido": round(faturamento - desconto, 2),
        "pedidos_pendentes": estatisticas["pendentes"],
        "pedidos_aprovados": estatisticas["aprovados"],
        "pedidos_cancelados": estatisticas["cancelados"],
        "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0,
    }
