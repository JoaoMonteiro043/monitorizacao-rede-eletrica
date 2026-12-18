# Biblioteca para enviar pedidos HTTP
import requests

# Biblioteca para gerar valores aleatórios
import random

# Biblioteca para introduzir tempos de espera
import time

# Endereço do servidor
URL = "http://127.0.0.1:8000/medicoes"


# Escolhe aleatoriamente uma situação da rede elétrica
def escolher_situacao():
    situacao = random.choices(
        ["normal", "sobretensao", "subtensao", "interrupcao"],
        weights=[85, 5, 5, 5],
        k=1
    )[0]
    return situacao


# Define a duração da situação em número de medições
def definir_duracao(situacao):
    if situacao == "normal":
        return random.randint(5, 15)
    elif situacao == "sobretensao":
        return random.randint(2, 8)
    elif situacao == "subtensao":
        return random.randint(2, 8)
    else:
        return random.randint(1, 5)


# Gera uma tensão de acordo com a situação escolhida
def gerar_tensao(situacao):
    if situacao == "normal":
        tensao = random.uniform(225, 235)
    elif situacao == "sobretensao":
        tensao = random.uniform(255, 270)
    elif situacao == "subtensao":
        tensao = random.uniform(170, 200)
    else:
        tensao = 0.0

    # Arredonda a tensão a duas casas decimais
    return round(tensao, 2)


# Mensagem de início do simulador
print("Simulador de tensao iniciado")

# Ciclo infinito responsável por gerar novas situações
while True:
    situacao = escolher_situacao()
    duracao = definir_duracao(situacao)

    print(f"\nSituacao simulada: {situacao}")
    print(f"Numero de medicoes: {duracao}")

    # Mantém a mesma situação durante várias medições
    for i in range(duracao):
        tensao = gerar_tensao(situacao)
        dados = {"tensao": tensao}

        try:
            # Envia a medição em formato JSON
            resposta = requests.post(URL, json=dados, timeout=5)
            resposta.raise_for_status()

            print(f"Medicao {i + 1}/{duracao}: {tensao} V")
            print(resposta.json())

        except requests.exceptions.RequestException as erro:
            print(f"Erro de comunicacao: {erro}")

        # Aguarda um segundo antes da próxima medição
        time.sleep(1)
