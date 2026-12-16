"""256-byte memory and loader for the Vole program file format."""

MEMORY_SIZE = 256


class Memory:
    def __init__(self):
        self.cells = [0] * MEMORY_SIZE
        # Tracks writes performed by the simulated program, not file loading.
        self.changed_addresses = set()

    def read_byte(self, address):
        if not isinstance(address, int) or not 0 <= address < MEMORY_SIZE:
            raise ValueError("Adres 00 ile FF arasında olmalı.")
        return self.cells[address]

    def write_byte(self, address, value):
        if not isinstance(address, int) or not 0 <= address < MEMORY_SIZE:
            raise ValueError("Adres 00 ile FF arasında olmalı.")
        if not isinstance(value, int) or not 0 <= value <= 0xFF:
            raise ValueError("Değer 00 ile FF arasında olmalı.")

        if self.cells[address] != value:
            self.changed_addresses.add(address)
        self.cells[address] = value


def load_program_file(filename, memory):
    """Load ADDRESS: VALUE records: two digits for data, four for an instruction."""
    loaded_addresses = set()
    record_count = 0

    with open(filename, "r", encoding="utf-8") as program_file:
        for line_number, original_line in enumerate(program_file, start=1):
            line = original_line.split(";", 1)[0].strip()
            if not line:
                continue

            if line.count(":") != 1:
                raise ValueError(
                    f"Satır {line_number}: ADDRESS: VALUE biçimi bekleniyor."
                )

            address_text, value_text = (part.strip() for part in line.split(":"))
            if len(address_text) != 2 or any(
                digit not in "0123456789abcdefABCDEF" for digit in address_text
            ):
                raise ValueError(
                    f"Satır {line_number}: adres iki hex basamağı olmalı (00..FF)."
                )
            if len(value_text) not in (2, 4) or any(
                digit not in "0123456789abcdefABCDEF" for digit in value_text
            ):
                raise ValueError(
                    f"Satır {line_number}: değer iki veya dört hex basamağı olmalı."
                )

            address = int(address_text, 16)
            value_bytes = [
                int(value_text[index:index + 2], 16)
                for index in range(0, len(value_text), 2)
            ]
            if address + len(value_bytes) > MEMORY_SIZE:
                raise ValueError(
                    f"Satır {line_number}: veri FF adresini aşıyor."
                )

            for offset, byte in enumerate(value_bytes):
                current_address = address + offset
                if current_address in loaded_addresses:
                    raise ValueError(
                        f"Satır {line_number}: {current_address:02X} adresi "
                        "dosyada birden fazla kullanılmış."
                    )

                # Loading initializes memory; it is not a runtime CPU write.
                memory.cells[current_address] = byte
                loaded_addresses.add(current_address)
            record_count += 1

    if record_count == 0:
        raise ValueError("Program dosyasında yüklenecek kayıt yok.")

    return memory
