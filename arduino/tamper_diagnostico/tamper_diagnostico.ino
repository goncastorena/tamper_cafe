#include <Wire.h>
#include <U8g2lib.h>
#include <HX711.h>

// Ajustar solo despues de identificar la pantalla y el circuito de botones.
#ifndef PANTALLA_SH1106
#define PANTALLA_SH1106 1
#endif
#ifndef BOTONES_PCF_CONFIRMADOS
#define BOTONES_PCF_CONFIRMADOS 0
#endif

constexpr uint8_t OLED_I2C = 0x3C;
constexpr uint8_t PCF_I2C = 0x20;
constexpr uint8_t HX_DT = D6;
constexpr uint8_t HX_SCK = D5;

#if PANTALLA_SH1106
U8G2_SH1106_128X64_NONAME_F_HW_I2C pantalla(U8G2_R0, U8X8_PIN_NONE);
#else
U8G2_SSD1306_128X64_NONAME_F_HW_I2C pantalla(U8G2_R0, U8X8_PIN_NONE);
#endif

HX711 bascula;
bool oledDisponible = false;
bool muestraDisponible = false;
bool botonesDisponibles = false;
long ultimaMuestra = 0;
long referencia = 0;
uint8_t botonesAnteriores = 0xFF;
unsigned long ultimoBoton = 0;
unsigned long ultimoReporte = 0;
unsigned long ultimaLectura = 0;

bool respondeI2C(uint8_t direccion) {
  Wire.beginTransmission(direccion);
  return Wire.endTransmission() == 0;
}

void ponerReferencia() {
  if (!muestraDisponible) {
    Serial.println(F("Sin muestra HX711: no se puede poner referencia."));
    return;
  }
  referencia = ultimaMuestra;
  Serial.println(F("Referencia establecida con la ultima muestra (no es calibracion)."));
}

void atenderBotones() {
#if BOTONES_PCF_CONFIRMADOS
  Wire.beginTransmission(PCF_I2C);
  Wire.write(0xFF);
  if (Wire.endTransmission() != 0 || Wire.requestFrom(PCF_I2C, uint8_t(1)) != 1) {
    if (botonesDisponibles) Serial.println(F("Error de comunicacion PCF8574."));
    botonesDisponibles = false;
    botonesAnteriores = 0xFF;
    return;
  }
  botonesDisponibles = true;
  uint8_t botones = Wire.read();
  uint8_t pulsados = botonesAnteriores & ~botones;
  botonesAnteriores = botones;
  if (pulsados && millis() - ultimoBoton >= 150) {
    ultimoBoton = millis();
    if (pulsados & 0x01) ponerReferencia();
    if (pulsados & 0x02) {
      referencia = 0;
      Serial.println(F("Referencia borrada."));
    }
  }
#endif
}

void mostrarEstado() {
  if (!oledDisponible) return;
  pantalla.clearBuffer();
  pantalla.setFont(u8g2_font_6x10_tf);
  pantalla.drawStr(0, 9, "DIAGNOSTICO - SIN MOTORES");
  if (muestraDisponible) {
    pantalla.setCursor(0, 25);
    pantalla.print(F("HX bruto: "));
    pantalla.print(ultimaMuestra);
    pantalla.setCursor(0, 37);
    pantalla.print(F("Delta: "));
    pantalla.print(ultimaMuestra - referencia);
  } else {
    pantalla.drawStr(0, 25, "HX711: SIN DATOS");
  }
#if BOTONES_PCF_CONFIRMADOS
  pantalla.drawStr(0, 52, botonesDisponibles ? "K1: ref  K2: borrar" : "PCF: SIN RESPUESTA");
#else
  pantalla.drawStr(0, 52, "Botones sin confirmar");
#endif
  pantalla.drawStr(0, 63, "No muestra fuerza real");
  pantalla.sendBuffer();
}

void setup() {
  Serial.begin(115200);
  Wire.begin(D2, D1);
  Serial.println();
  Serial.println(F("Diagnostico sin movimiento. Desconectar potencia de servos."));
  Serial.println(F("Comandos: t = referencia, r = borrar referencia."));
  oledDisponible = respondeI2C(OLED_I2C);
  if (oledDisponible) {
    pantalla.setI2CAddress(OLED_I2C << 1);
    pantalla.begin();
  } else {
    Serial.println(F("OLED no responde en I2C; revisar direccion y cableado."));
  }
  bascula.begin(HX_DT, HX_SCK);
}

void loop() {
  if (bascula.is_ready()) {
    ultimaMuestra = bascula.read();
    muestraDisponible = true;
    ultimaLectura = millis();
  } else if (muestraDisponible && millis() - ultimaLectura > 2000) {
    muestraDisponible = false;
    Serial.println(F("HX711 dejo de enviar datos."));
  }
  while (Serial.available()) {
    int comando = Serial.read();
    if (comando == 't' || comando == 'T') ponerReferencia();
    if (comando == 'r' || comando == 'R') referencia = 0;
  }
  atenderBotones();
  if (millis() - ultimoReporte >= 1000) {
    ultimoReporte = millis();
    if (muestraDisponible) {
      Serial.print(F("HX711 bruto: "));
      Serial.print(ultimaMuestra);
      Serial.print(F(" | delta: "));
      Serial.println(ultimaMuestra - referencia);
    } else {
      Serial.println(F("HX711 sin datos; revisar conexion y puente."));
    }
    mostrarEstado();
  }
  delay(10);
}
