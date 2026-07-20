#include "pwm_driver.h"
#include "config.h"

#include "hardware/pwm.h"
#include "hardware/gpio.h"

// PWM frequency ≈ 25 kHz
// f = 125 MHz / (wrap + 1)
//   = 125 MHz / 5000

void PwmDriver::begin()
{
    pinMode(Config::FAN_PWM_PIN, OUTPUT);

    slice = pwm_gpio_to_slice_num(Config::FAN_PWM_PIN);
    channel = pwm_gpio_to_channel(Config::FAN_PWM_PIN);

    pwm_config cfg = pwm_get_default_config();

    pwm_config_set_clkdiv(&cfg, Config::PWM_CLOCK_DIVIDER);
    pwm_config_set_wrap(&cfg, Config::PWM_WRAP);

    pwm_init(slice, &cfg, false);

    // Important: connect GPIO pin to PWM hardware
    gpio_set_function(
        Config::FAN_PWM_PIN,
        GPIO_FUNC_PWM
    );

    setDutyCycle(0);

    pwm_set_enabled(slice, true);

    Serial.println("PWM initialized at 25 kHz");
}


void PwmDriver::setDutyCycle(float percentage)
{
    percentage = constrain(percentage, 0.0f, 100.0f);

    uint16_t level =
        (uint16_t)(
            Config::PWM_WRAP * percentage / 100.0f
        );

    pwm_set_chan_level(
        slice,
        channel,
        level
    );
}