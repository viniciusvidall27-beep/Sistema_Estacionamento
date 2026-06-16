"""
Sistema de Controle de Estacionamento
Programação de Computadores - Universidade Positivo - 2026/1
Trabalho Final A1
"""

import re

# Quantidade máxima de veículos que podem ficar estacionados
CAPACIDADE_MAXIMA = 10


# ───────────────────── FUNÇÕES DE VALIDAÇÃO ─────────────────────

def validar_placa(placa):
    """Devolve True se a placa esta no formato AAA-1234 (tres letras, hifen, quatro digitos)."""
    placa = placa.upper().strip()
    if len(placa) != 8:
        return False
    if placa[3] != "-":
        return False
    letras = placa[:3]
    numeros = placa[4:]
    if not letras.isalpha():
        return False
    if not numeros.isdigit():
        return False
    return True


def validar_horario(horario):
    """Devolve True se o horario esta no formato HH:MM com valores validos."""
    horario = horario.strip()
    if len(horario) != 5:
        return False
    if horario[2] != ":":
        return False
    parte_hora = horario[:2]
    parte_min = horario[3:]
    if not parte_hora.isdigit() or not parte_min.isdigit():
        return False
    hora = int(parte_hora)
    minuto = int(parte_min)
    if hora > 23:
        return False
    if minuto > 59:
        return False
    return True


def horario_para_minutos(horario):
    """Converte horario HH:MM em total de minutos desde meia-noite."""
    hora, minuto = horario.split(":")
    return int(hora) * 60 + int(minuto)


def calcular_valor(minutos):
    """
    Calcula o valor a pagar conforme a tabela:
    - Primeira hora (ate 60 min): R$ 5,00
    - Cada 15 minutos adicionais ou fracao: R$ 2,00
    """
    if minutos <= 60:
        return 5.0

    minutos_extras = minutos - 60

    # Qualquer período adicional de até 15 minutos já gera uma nova cobrança
    blocos = (minutos_extras + 14) // 15

    return 5.0 + blocos * 2.0


# ───────────────────── FUNÇÕES PRINCIPAIS DO SISTEMA ─────────────────────

def cadastrar_veiculo(veiculos):
    """Solicita dados e registra um novo veiculo no estacionamento."""

    # Antes de cadastrar, verifica se ainda existe vaga disponível
    if len(veiculos) >= CAPACIDADE_MAXIMA:
        print("Estacionamento lotado. Nao foi possivel cadastrar.")
        return

    # Solicita a placa do veículo e confere se está no formato correto
    placa = input("Placa (formato ABC-1234): ").strip().upper()

    if not validar_placa(placa):
        print("Placa invalida. Use o formato ABC-1234.")
        return

    # Impede que o mesmo veículo seja cadastrado duas vezes
    for v in veiculos:
        if v["placa"] == placa:
            print("Essa placa ja esta cadastrada no estacionamento.")
            return

    # Recebe o horário de entrada e verifica se ele é válido
    horario = input("Horario de entrada (HH:MM): ").strip()

    if not validar_horario(horario):
        if ":" not in horario or len(horario) != 5:
            print("Horario invalido. Use o formato HH:MM (exemplo 08:30).")
        else:
            print("Horario invalido. Hora entre 00 e 23, minuto entre 00 e 59.")
        return

    # Recebe o tipo do veículo. Caso seja informado algo diferente,
    # o sistema considera como carro por padrão.
    tipo = input("Tipo do veiculo (carro / moto): ").strip().lower()

    if tipo not in ("carro", "moto"):
        tipo = "carro"

    # Procura a primeira vaga livre para estacionar o veículo
    vagas_ocupadas = {v["vaga"] for v in veiculos}

    vaga = 1
    while vaga in vagas_ocupadas:
        vaga += 1

    veiculos.append({
        "placa": placa,
        "entrada": horario,
        "vaga": vaga,
        "tipo": tipo
    })

    print(f"Veiculo {placa} cadastrado na vaga {vaga}.")


def remover_veiculo(veiculos):
    """Solicita a placa, calcula o valor e remove o veiculo do estacionamento."""

    placa = input("Placa do veiculo que esta saindo: ").strip().upper()

    if not validar_placa(placa):
        print("Placa invalida. Use o formato ABC-1234.")
        return

    # Procura na lista o veículo correspondente à placa informada
    veiculo = None

    for v in veiculos:
        if v["placa"] == placa:
            veiculo = v
            break

    if veiculo is None:
        print("Placa nao encontrada no estacionamento.")
        return

    # Solicita o horário de saída e verifica se ele é válido
    horario_saida = input("Horario de saida (HH:MM): ").strip()

    if not validar_horario(horario_saida):
        if ":" not in horario_saida or len(horario_saida) != 5:
            print("Horario invalido. Use o formato HH:MM (exemplo 08:30).")
        else:
            print("Horario invalido. Hora entre 00 e 23, minuto entre 00 e 59.")
        return

    min_entrada = horario_para_minutos(veiculo["entrada"])
    min_saida = horario_para_minutos(horario_saida)

    if min_saida < min_entrada:
        print("O horario de saida nao pode ser anterior ao de entrada.")
        return

    permanencia = min_saida - min_entrada
    valor = calcular_valor(permanencia)

    print()
    print(f"Placa:      {veiculo['placa']}")
    print(f"Entrada:    {veiculo['entrada']}")
    print(f"Saida:      {horario_saida}")
    print(f"Permanencia: {permanencia} min")
    print(f"Total a pagar: R$ {valor:.2f}")

    vaga = veiculo["vaga"]
    veiculos.remove(veiculo)

    print(f"Vaga {vaga} liberada.")


def listar_veiculos(veiculos):
    """Exibe a tabela de veiculos atualmente estacionados."""

    if not veiculos:
        print("Nenhum veiculo estacionado no momento.")
        return

    print()
    print(f"{'Vaga':<6} {'Placa':<10} {'Entrada':<10} {'Tipo':<6}")
    print("-" * 36)

    for v in sorted(veiculos, key=lambda x: x["vaga"]):
        print(f"{v['vaga']:<6} {v['placa']:<10} {v['entrada']:<10} {v['tipo']:<6}")

    print()


def consultar_vagas(veiculos):
    """Mostra quantas vagas estao livres e quais estao ocupadas."""

    ocupadas = len(veiculos)
    livres = CAPACIDADE_MAXIMA - ocupadas

    print(f"Vagas ocupadas: {ocupadas}/{CAPACIDADE_MAXIMA}")
    print(f"Vagas livres:   {livres}/{CAPACIDADE_MAXIMA}")


# ───────────────────────── MENU DO SISTEMA ─────────────────────────

def exibir_menu():
    """Exibe as opções disponíveis para o usuário."""

    print()
    print("=" * 40)
    print("      ESTACIONAMENTO - MENU")
    print("=" * 40)
    print("1 - Entrada de veiculo")
    print("2 - Saida de veiculo")
    print("3 - Listar veiculos estacionados")
    print("4 - Consultar vagas")
    print("0 - Encerrar")
    print("=" * 40)


def main():
    """
    Responsável por manter o sistema em execução e direcionar
    cada opção escolhida pelo usuário para a função correspondente.
    """

    veiculos = []

    while True:
        exibir_menu()

        opcao = input("Escolha uma opcao: ").strip()

        if opcao == "1":
            cadastrar_veiculo(veiculos)

        elif opcao == "2":
            remover_veiculo(veiculos)

        elif opcao == "3":
            listar_veiculos(veiculos)

        elif opcao == "4":
            consultar_vagas(veiculos)

        elif opcao == "0":
            print("Sistema encerrado. Ate logo!")
            break

        else:
            print("Opcao invalida. Escolha um numero do menu.")


if __name__ == "__main__":
    main()