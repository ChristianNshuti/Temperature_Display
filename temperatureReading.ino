#include <DHT.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

// ── Pin definitions ───────────────────────────────────────────
#define DHT_PIN     2       // DHT11 DATA → D2
#define LCD_PWR_PIN 7       // LCD VCC powered via D7 (set HIGH)
#define DHT_TYPE    DHT11

// ── Candidate name (change this) ─────────────────────────────
const String CANDIDATE_NAME = "Christian";

// ── Hardware objects ──────────────────────────────────────────
DHT dht(DHT_PIN, DHT_TYPE);
LiquidCrystal_I2C lcd(0x27, 16, 2);  // Try 0x3F if display is blank

// ── Scrolling state ───────────────────────────────────────────
int  scrollPos        = 0;
bool needsScroll      = false;
unsigned long lastScrollTime = 0;
const int SCROLL_DELAY = 300;  // ms between each scroll step

// ── Reading state ─────────────────────────────────────────────
unsigned long lastReadTime = 0;
const int READ_DELAY = 2000;   // DHT11 needs ≥2 s between reads
float currentTemp = 0.0;

void setup() {
  Serial.begin(9600);

  // Power the LCD via D7
  pinMode(LCD_PWR_PIN, OUTPUT);
  digitalWrite(LCD_PWR_PIN, HIGH);
  delay(100);  // Let LCD stabilise

  // Init LCD
  lcd.init();
  lcd.backlight();

  // Init DHT11
  dht.begin();

  // Decide once if the name needs scrolling
  needsScroll = (CANDIDATE_NAME.length() > 16);

  Serial.println("=== Temperature Logger Started ===");
  Serial.println("Candidate: " + CANDIDATE_NAME);
  Serial.println("==================================");
}

void loop() {
  unsigned long now = millis();

  // ── 1. Read temperature every 2 s ──────────────────────────
  if (now - lastReadTime >= READ_DELAY) {
    lastReadTime = now;
    float t = dht.readTemperature();  // Celsius

    if (!isnan(t)) {
      currentTemp = t;

      // Send to PC via serial
      Serial.print("Temperature: ");
      Serial.print(currentTemp, 1);
      Serial.println(" °C");

      // Update LCD row 2
      lcd.setCursor(0, 1);
      lcd.print("Temp: ");
      lcd.print(currentTemp, 1);
      lcd.print((char)223);  // degree symbol °
      lcd.print("C   ");    // trailing spaces clear old digits
    } else {
      Serial.println("DHT11 read error — check wiring");
      lcd.setCursor(0, 1);
      lcd.print("Sensor error!   ");
    }

    // If name fits on one line, write it once here
    if (!needsScroll) {
      lcd.setCursor(0, 0);
      lcd.print(CANDIDATE_NAME);
    }
  }

  // ── 2. Scroll the name on row 1 (only if > 16 chars) ───────
  if (needsScroll && (now - lastScrollTime >= SCROLL_DELAY)) {
    lastScrollTime = now;

    // Build a 16-char window with leading/trailing spaces for
    // a smooth marquee effect
    String padded = CANDIDATE_NAME + "                ";  // 16 spaces
    String window = padded.substring(scrollPos, scrollPos + 16);

    lcd.setCursor(0, 0);
    lcd.print(window);

    scrollPos++;
    if (scrollPos > (int)CANDIDATE_NAME.length()) {
      scrollPos = 0;  // wrap around
    }
  }
}