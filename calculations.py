from datetime import date

def idade(data_nascimento):
    hoje = date.today()
    return hoje.year - data_nascimento.year - ((hoje.month, hoje.day) < (data_nascimento.month, data_nascimento.day))

def calcular_premio(veiculo, cliente, coberturas):
    base = veiculo.valor_referencia * 0.04  # 4% base
    # Fatores de risco simples
    id_cli = idade(cliente.data_nascimento)
    if id_cli < 25:
        base *= 1.25
    if veiculo.uso == "app":
        base *= 1.15
    # Soma de coberturas
    total = base
    coberturas_calc = []
    for c in coberturas:
        adicional = base * c.fator_base
        coberturas_calc.append((c, adicional))
        total += adicional
    return total, coberturas_calc