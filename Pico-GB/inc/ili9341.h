/**
 * ILI9341 SPI LCD Driver for Raspberry Pi Pico (RP2040)
 * Resolution: 320x240 pixels (Landscape)
 */

#pragma once

#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>

#define ILI9341_TFTWIDTH   320
#define ILI9341_TFTHEIGHT  240

/* Game Boy DMG Resolution */
#define GB_LCD_WIDTH       160
#define GB_LCD_HEIGHT      144

/* Centering offsets for 160x144 on 320x240 screen */
#define GB_OFFSET_X        ((ILI9341_TFTWIDTH - GB_LCD_WIDTH) / 2)   /* 80 */
#define GB_OFFSET_Y        ((ILI9341_TFTHEIGHT - GB_LCD_HEIGHT) / 2) /* 48 */

/* Display scale options */
#define DISPLAY_SCALE_CENTERED  0  /* 1:1 pixel exact (160x144 centered with black borders) */
#define DISPLAY_SCALE_WIDE_2X   1  /* 2x horizontal integer scale (320x144 centered vertically) */

#define CURRENT_DISPLAY_SCALE   DISPLAY_SCALE_CENTERED

/* Hardware control hooks implemented in main.c */
void ili9341_set_rst(bool state);
void ili9341_set_rs(bool state);
void ili9341_set_cs(bool state);
void ili9341_set_led(bool state);
void ili9341_delay_ms(unsigned ms);

/* Driver functions */
void ili9341_init(void);
void ili9341_set_window(uint16_t x0, uint16_t y0, uint16_t x1, uint16_t y1);
void ili9341_fill(uint16_t color);
void ili9341_fill_rect(uint16_t x, uint16_t y, uint16_t w, uint16_t h, uint16_t color);
void ili9341_write_pixels(const uint16_t *pixels, size_t count);
void ili9341_draw_gb_line(uint8_t line, const uint16_t *pixels);
void ili9341_draw_char(char c, uint16_t x, uint16_t y, uint16_t fg, uint16_t bg);
void ili9341_text(const char *str, uint16_t x, uint16_t y, uint16_t fg, uint16_t bg);
