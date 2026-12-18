# Sistema de Monitorização e Deteção de Anomalias na Rede Elétrica

## Enquadramento

Projeto académico desenvolvido no âmbito da unidade curricular de Gestão de Projetos da ESTG-IPVC.

**Autor:** João Monteiro — n.º 26611

## Objetivo

Desenvolver um protótipo capaz de receber, armazenar, classificar e visualizar medições de tensão, identificando situações de sobretensão, subtensão e interrupção.

## Tecnologias utilizadas

- Python
- FastAPI
- SQLite
- Streamlit
- Arduino UNO R4 WiFi
- Comunicação HTTP e JSON

## Instalação

É necessário ter o Python instalado.

Na pasta do projeto, executar:

```bash
py -m pip install -r requirements.txt
```

## Execução do MVP

Abrir três terminais na pasta do projeto.

**Terminal 1 — Servidor**

```bash
py -m uvicorn main:app --host 0.0.0.0 --port 8000
```

**Terminal 2 — Simulador**

```bash
py simulador.py
```

**Terminal 3 — Interface gráfica**

```bash
py -m streamlit run gui.py
```

A interface gráfica pode ser consultada através do endereço:

http://localhost:8501

## Funcionalidades

- Receção e armazenamento de medições.
- Classificação automática de anomalias.
- Visualização gráfica da tensão.
- Consulta do histórico de eventos.
- Registo da duração e dos valores extremos das anomalias.
- Atualização automática da interface.
- Comunicação com o Arduino por Wi-Fi.

## Utilização do Arduino

Para utilizar o Arduino UNO R4 WiFi, é necessário configurar a ligação à rede Wi-Fi e indicar o endereço IP do computador onde o servidor está em execução.

O Arduino e o computador devem estar ligados à mesma rede local.

O simulador Python pode ser interrompido durante os testes com o Arduino.

## Limitações atuais

A aquisição analógica encontra-se em fase de validação experimental. Foi identificado um desvio na leitura da referência nominal de 3,3 V, encontrando-se a calibração do ADC e a integração da aquisição analógica com o servidor por concluir.

O MVP pode ser demonstrado integralmente na vertente de software através do simulador, sem necessidade de hardware.

Os testes físicos devem ser realizados com sinais de baixa tensão seguros, sem ligação direta à rede elétrica.
