
// Entrada analogica utilizada
const int pino_adc = A2;

// Tensao de referencia nominal do ADC
const float vref = 5.0;

// Resolucao do ADC
const int bits = 14;

// Valor digital maximo: 2^14 - 1
const int adc_max = 16383;


void setup() {

  // Inicializa a comunicacao serie
  Serial.begin(115200);

  // Configura o ADC para 14 bits
  analogReadResolution(bits);

  delay(2000);

  Serial.println("Teste do ADC - Arduino UNO R4 WiFi");
  Serial.println("--------------------------------");
}


void loop() {

  // Le o valor digital da entrada analogica
  int valor_adc = analogRead(pino_adc);

  // Converte o valor digital em tensao
  float tensao = (valor_adc * vref) / adc_max;

  // Apresenta o valor digital
  Serial.print("Valor ADC: ");
  Serial.print(valor_adc);

  // Apresenta a tensao calculada
  Serial.print(" | Tensao: ");
  Serial.print(tensao, 3);
  Serial.println(" V");

  // Aguarda um segundo
  delay(1000);
}

