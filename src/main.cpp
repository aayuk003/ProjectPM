#include <Arduino.h>

#define POT_PIN PA0

volatile uint32_t adcValue = 0;
volatile float voltage = 0.0;
volatile float percentage = 0.0;

void setup()
{
    pinMode(POT_PIN, INPUT_ANALOG);
    pinMode(PC13, OUTPUT);

    analogReadResolution(12);
}

void loop()
{
    adcValue = analogRead(POT_PIN);

    voltage = adcValue * 3.3f / 4095.0f;

    percentage = adcValue * 100.0f / 4095.0f;

    digitalToggle(PC13);

    delay(100);
}
