# Pico-GB: Handheld Game Boy (DMG) Emulator for RP2040

A high-performance Game Boy (DMG) handheld console emulator running on the **Raspberry Pi RP2040** (or RP2040 USB-C clone), featuring a **2.8" SPI ILI9341 TFT Display (320×240)** with pixel-perfect integer rendering, MicroSD card game library support, direct flash game loading, and internal pull-up button controls.

Based on the [Peanut-GB](https://github.com/deltabeard/Peanut-GB) core and [RP2040-GB / Pico-GB](https://github.com/YouMakeTech/Pico-GB).

---

## Features

* **Display**: 2.8" SPI TFT LCD (ILI9341 controller, 320×240 landscape). Pixel-accurate 160×144 Game Boy resolution centered with crisp black borders.
* **Overclocking**: RP2040 CPU overclocked to 266 MHz for a locked 60 FPS emulation speed without frame drop.
* **Storage Options**:
  * **MicroSD Card**: Store multiple `.gb` ROMs and battery saves with a full on-screen graphical selection menu.
  * **Direct Flash (No SD Card Needed)**: Package any `.gb` game directly with the emulator into a single `.uf2` file and drag-and-drop via USB.
* **Controls**:
  * 8 Game Boy buttons (D-Pad + A, B, SELECT, START) with internal pull-up resistors (no external resistors needed; wire directly to GND).
  * In-game hotkey combos (palette swap, fast-forward, exit to menu).
  * USB Serial keyboard control for testing directly from your computer.
* **Palette Engine**: Automatic Game Boy Color bootstrap palette detection based on game title, plus 12 manual color palettes switchable on the fly.
* **Auto-Boot Fallback**: If no SD card is detected, the emulator automatically checks onboard flash memory and launches the installed game without needing extra button presses.

---

## Hardware Requirements

| Component | Description |
| :--- | :--- |
| **Microcontroller** | Raspberry Pi Pico or RP2040 Clone (2MB QSPI Flash, USB-C recommended) |
| **Display** | 2.8" SPI TFT LCD Module with ILI9341 driver (320×240) |
| **Storage (Optional)** | MicroSD card (FAT32, 1GB–32GB) or display onboard SD slot (header J4) |
| **Controls** | 8 momentary tactile pushbuttons (6×6mm) |
| **Wiring** | Breadboard or perfboard, Dupont jumper wires |
| **Power** | 5V via USB-C / Micro-USB cable |

---

## Wiring & Pinout Guide

### 1. ILI9341 Display (SPI0)

The display communicates over RP2040 SPI0.

| Display Pin (Module) | RP2040 GPIO | Physical Pin | Function |
| :--- | :--- | :--- | :--- |
| **VCC** | 3V3 (OUT) or VBUS | Pin 36 (3.3V) or Pin 40 (5V) | Power supply |
| **GND** | GND | Pin 3, 8, 13, 18, 23, 28, or 38 | Ground |
| **CS** | **GP17** | Pin 22 | Chip Select (SPI0 CSn) |
| **RESET / RST** | **GP21** | Pin 27 | Hardware Reset |
| **DC / RS** | **GP20** | Pin 26 | Data / Command select |
| **SDI / MOSI** | **GP19** | Pin 25 | SPI Data In (SPI0 TX) |
| **SCK / CLK** | **GP18** | Pin 24 | SPI Clock (SPI0 SCK) |
| **LED** | **GP22** or 3V3 | Pin 29 | Backlight control |
| **SDO / MISO** | *Not connected* | — | Not needed for display writes |

---

### 2. MicroSD Card (SPI1)

The MicroSD card connects to RP2040 SPI1. On typical 2.8" ILI9341 display modules, these pins are on the secondary **`J4`** header.

| MicroSD Pin | RP2040 GPIO | Physical Pin | Function |
| :--- | :--- | :--- | :--- |
| **SD_MISO / SD_DO** | **GP12** | Pin 16 | SPI Data Out (SPI1 RX) |
| **SD_CS** | **GP13** | Pin 17 | Chip Select (SPI1 CSn) |
| **SD_SCK / SD_CLK** | **GP14** | Pin 19 | SPI Clock (SPI1 SCK) |
| **SD_MOSI / SD_DI** | **GP15** | Pin 20 | SPI Data In (SPI1 TX) |
| **VCC & GND** | 3V3 & GND | Pin 36 & Pin 18 | Shared with display power |

---

### 3. Game Boy Buttons

All buttons are configured with **internal pull-up resistors** (`gpio_pull_up`). 
Connect one leg of each button to the designated GPIO pin, and the other leg to **GND**.

| Button | RP2040 GPIO | Physical Pin | Action |
| :--- | :--- | :--- | :--- |
| **D-PAD UP** | **GP2** | Pin 4 | Move Up / Menu Up |
| **D-PAD DOWN** | **GP3** | Pin 5 | Move Down / Menu Down |
| **D-PAD LEFT** | **GP4** | Pin 6 | Move Left / Previous Page |
| **D-PAD RIGHT** | **GP5** | Pin 7 | Move Right / Next Page |
| **BUTTON A** | **GP6** | Pin 9 | A / Select ROM from list |
| **BUTTON B** | **GP7** | Pin 10 | B / Select ROM from list |
| **SELECT** | **GP8** | Pin 11 | Select |
| **START** | **GP9** | Pin 12 | Start / Run flash ROM |

---

## How to Play

### Method A: Play Immediately Without an SD Card (Drag-and-Drop)

If you have not wired an SD card yet, you can boot games directly from the RP2040's onboard flash memory:

1. Put your RP2040 board in bootloader mode:
   * Hold the **BOOTSEL** button and plug the USB cable into your computer (or tap RESET while holding BOOTSEL).
   * A mass storage drive named `RPI-RP2` will appear.
2. Drag and drop the ready-to-play bundle:
   * **[`Pico_GB_Zelda_ALL_IN_ONE.uf2`](file:///run/media/ayoub/Data/Projects/Gameboy%20emulator%20/Pico_GB_Zelda_ALL_IN_ONE.uf2)**
3. The board reboots automatically and starts *The Legend of Zelda: Link's Awakening* directly!

#### To Flash Any Other Game Boy ROM (.gb):
Use the included packaging script:
```bash
python3 "/run/media/ayoub/Data/Projects/Gameboy emulator /Pico-GB/tools/rom_to_uf2.py" "path/to/game.gb"
```
This produces:
* `build/<game>_rom.uf2`: Flashes only the game to flash memory without touching the firmware.
* `build/Pico_GB_<game>_ALL_IN_ONE.uf2`: Combined firmware + game image. Drag this onto `RPI-RP2` anytime.

---

### Method B: Use a MicroSD Card (Multi-Game Library)

1. **Format the MicroSD Card**:
   * Must be formatted as **FAT32** with an **MBR** (Master Boot Record) partition table.
   * exFAT and NTFS are **not** supported by microcontroller SPI filesystems.
   * Cards 32GB or smaller are recommended.
2. **Copy Game ROMs**:
   * Place your `.gb` files directly into the **root folder** of the MicroSD card (e.g. `E:\tetris.gb`, `E:\pokemon_red.gb`).
   * Subfolders are ignored.
3. **Insert the card** into the SD slot and power on the Pico.
4. **Browse & Play**:
   * Use **UP / DOWN** to highlight a game.
   * Use **LEFT / RIGHT** to navigate through pages (22 games per page).
   * Press **A** or **B** to load the selected game into flash and play!
   * Press **START** to resume the last played game directly.

---

## In-Game Controls & Hotkeys

### Hardware Hotkeys (Hold SELECT)
* **SELECT + START**: Save cartridge RAM to SD card and return to the game selector menu.
* **SELECT + RIGHT**: Cycle forward through color palettes.
* **SELECT + LEFT**: Cycle backward through color palettes.
* **SELECT + A**: Toggle frame-skip mode (Fast-Forward).

### USB Serial Debug Controls
You can control the emulator from your computer's terminal via USB serial (115200 baud) without physical buttons:

| Key | Emulator Input |
| :--- | :--- |
| `8` | Up |
| `2` | Down |
| `4` | Left |
| `6` | Right |
| `z` or `w` | Button A |
| `x` | Button B |
| `Enter` | START |
| `Backspace` | SELECT |
| `q` | Quit to menu |
| `f` | Toggle frame-skip |
| `i` | Toggle interlace mode |
| `b` | Benchmark and print FPS |

---

## Building from Source

### Prerequisites
* Raspberry Pi Pico SDK (`pico-sdk` with submodules initialized)
* ARM GCC Toolchain (`arm-none-eabi-gcc`)
* CMake & Make

### One-Click Build Script
Run the automated build script:
```bash
cd "/run/media/ayoub/Data/Projects/Gameboy emulator /Pico-GB"
./build.sh
```
The compiled firmware will be located at:
* [`build/RP2040_GB.uf2`](file:///run/media/ayoub/Data/Projects/Gameboy%20emulator%20/Pico-GB/build/RP2040_GB.uf2)

---

## Troubleshooting

### 1. Screen is all white
* Verify SPI wiring: CS (GP17), SCK (GP18), MOSI/SDI (GP19), DC/RS (GP20), RST (GP21).
* Check that LED backlight is connected to 3.3V or GP22.
* Ensure you are running the updated firmware built for ILI9341 (not the original ILI9225).

### 2. "Failed to mount MicroSD!" error
* Check that header `J4` on the display is soldered and wired: MISO (GP12), CS (GP13), SCK (GP14), MOSI (GP15).
* Ensure the MicroSD card is formatted as **FAT32** (not exFAT).
* If you don't have an SD card yet, flash a game using [`Pico_GB_Zelda_ALL_IN_ONE.uf2`](file:///run/media/ayoub/Data/Projects/Gameboy%20emulator%20/Pico_GB_Zelda_ALL_IN_ONE.uf2) to play directly from flash.

### 3. "Failed to initialize ROM!" error
* This means the flash offset `0x10100000` does not contain a valid `.gb` ROM header.
* Flash a valid ROM using `rom_to_uf2.py` or insert an SD card with `.gb` files.

---

## License
MIT License. Emulation core powered by Peanut-GB.
