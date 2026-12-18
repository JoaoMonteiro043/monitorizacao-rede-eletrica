
// Biblioteca de comunicação Wi-Fi
// do Arduino UNO R4 WiFi
#include <WiFiS3.h>


// Nome da rede Wi-Fi (SSID)
const char* ssid = "GalaxyA52";

// Palavra-passe da rede Wi-Fi
const char* password = "12345768";

// Endereço IP do computador onde corre o servidor
const char* servidor = "192.168.109.201";

// Porta utilizada pelo servidor FastAPI
const int porta = 8000;

// Cria um objeto cliente para comunicação TCP
WiFiClient cliente;


// Função executada uma única vez
void setup() {

  // Inicializa a comunicação série
  Serial.begin(115200);

  // Aguarda dois segundos
  delay(2000);

  // Verifica se o módulo Wi-Fi está disponível
  if (WiFi.status() == WL_NO_MODULE) {

    Serial.println("Modulo Wi-Fi indisponivel");

    // Interrompe a execução do programa
    while (true) {
      delay(1000);
    }
  }

  // Apresenta uma mensagem no monitor série
  Serial.println("A estabelecer ligacao Wi-Fi...");

  // Inicia a ligação à rede Wi-Fi
  WiFi.begin(ssid, password);

  // Aguarda enquanto a ligação não for estabelecida
  while (WiFi.status() != WL_CONNECTED) {

    Serial.print(".");

    delay(1000);
  }

  // Confirma que a ligação foi estabelecida
  Serial.println();
  Serial.println("Ligacao Wi-Fi estabelecida!");

  // Apresenta o nome da rede
  Serial.print("Rede: ");
  Serial.println(WiFi.SSID());

  // Apresenta o endereço IP do Arduino
  Serial.print("Endereco IP: ");
  Serial.println(WiFi.localIP());

  // Apresenta a intensidade do sinal Wi-Fi
  Serial.print("Intensidade do sinal: ");
  Serial.print(WiFi.RSSI());
  Serial.println(" dBm");
}



// Função responsável por enviar uma medição ao servidor

// Funcao responsavel por enviar uma medicao ao servidor
void enviar_medicao(float tensao) {

  // Constroi os dados em formato JSON
  String dados = "{\"tensao\":" + String(tensao, 2) + "}";

  // Tenta estabelecer uma ligacao TCP
  if (cliente.connect(servidor, porta)) {

    // Constroi o pedido HTTP
    cliente.println("POST /medicoes HTTP/1.1");

    cliente.print("Host: ");
    cliente.print(servidor);
    cliente.print(":");
    cliente.println(porta);

    cliente.println("Content-Type: application/json");

    cliente.print("Content-Length: ");
    cliente.println(dados.length());

    cliente.println("Connection: close");
    cliente.println();

    // Envia os dados
    cliente.print(dados);

    // Variavel para guardar a resposta do servidor
    String resposta = "";

    // Regista o instante inicial de espera
    unsigned long inicio = millis();

    // Aguarda a resposta durante um maximo de 5 segundos
    while (millis() - inicio < 5000) {

      // Guarda os caracteres recebidos
      while (cliente.available()) {
        resposta += (char)cliente.read();
      }

      // Verifica se a resposta terminou
      if (!cliente.connected() && !cliente.available()) {
        break;
      }

      delay(1);
    }

    // Encerra a ligacao TCP
    cliente.stop();

    // Separa os cabecalhos HTTP do corpo da resposta
    int posicao = resposta.indexOf("\r\n\r\n");

    String corpo = "";

    if (posicao >= 0) {
      corpo = resposta.substring(posicao + 4);
    }

    // Verifica se o servidor confirmou a medicao
    if (resposta.startsWith("HTTP/1.1 200 ") &&
        corpo.indexOf("\"estado\":\"guardado\"") >= 0) {

      // Apresenta a classificacao devolvida pelo servidor
      Serial.print("Classificacao: ");

      if (corpo.indexOf("\"label\":\"normal\"") >= 0) {
        Serial.println("Normal");

      } else if (corpo.indexOf("\"label\":\"sobretensao\"") >= 0) {
        Serial.println("Sobretensao");

      } else if (corpo.indexOf("\"label\":\"subtensao\"") >= 0) {
        Serial.println("Subtensao");

      } else if (corpo.indexOf("\"label\":\"interrupcao\"") >= 0) {
        Serial.println("Interrupcao");

      } else {
        Serial.println("Desconhecida");
      }

      Serial.println("Medicao guardada com sucesso.");

    } else {

      // Apresenta um erro caso a medicao nao seja confirmada
      Serial.println("Erro: medicao nao confirmada pelo servidor");

      // Apresenta a resposta para facilitar o diagnostico
      Serial.println(resposta);
    }

  } else {

    Serial.println("Falha na ligacao ao servidor");
  }

  // Separador visual entre medicoes
  Serial.println("--------------------------------");
}




// Vetor com a sequência de tensões simuladas
float tensoes[] = {
  230.0, 232.0, 229.0,
  265.0, 270.0, 260.0,
  230.0,
  185.0, 190.0,
  230.0,
  0.0, 0.0,
  230.0
};

// Número total de valores existentes no vetor
const int num_medicoes = sizeof(tensoes) / sizeof(tensoes[0]);

// Índice da medição atual
int indice = 0;


// Função executada continuamente
void loop() {

  // Verifica se existe ligação Wi-Fi
  if (WiFi.status() == WL_CONNECTED) {

    // Obtém o próximo valor de tensão do vetor
    float tensao = tensoes[indice];

    // Apresenta a tensão simulada no monitor série
    Serial.print("Tensao simulada: ");
    Serial.print(tensao, 2);
    Serial.println(" V");

    // Envia a medição ao servidor
    enviar_medicao(tensao);

    // Avança para o próximo valor do vetor
    indice++;

    // Reinicia a sequência quando chega ao fim
    if (indice >= num_medicoes) {

      indice = 0;
    }

  } else {

    Serial.println("Wi-Fi desligado");
  }

  // Aguarda um segundo antes da próxima medição
  delay(1000);
}




