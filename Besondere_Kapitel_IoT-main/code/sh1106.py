import framebuf


class SH1106_I2C(framebuf.FrameBuffer):
    def __init__(self, width, height, i2c, addr=0x3C):
        self.width = width
        self.height = height
        self.i2c = i2c
        self.addr = addr
        self.pages = height // 8
        self.buffer = bytearray(self.pages * width)
        super().__init__(
            self.buffer,
            width,
            height,
            framebuf.MONO_VLSB
        )
        self.init_display()

    def write_cmd(self, cmd):
        self.i2c.writeto(
            self.addr,
            bytearray([0x00, cmd])
        )

    def write_data(self, data):
        self.i2c.writeto(
            self.addr,
            bytearray([0x40]) + data
        )

    def init_display(self):
        self.write_cmd(0xAE)
        self.write_cmd(0xD5)
        self.write_cmd(0x80)
        self.write_cmd(0xA8)
        self.write_cmd(0x3F)
        self.write_cmd(0xD3)
        self.write_cmd(0x00)
        self.write_cmd(0x40)
        self.write_cmd(0xAD)
        self.write_cmd(0x8B)
        self.write_cmd(0xA1)
        self.write_cmd(0xC8)
        self.write_cmd(0xDA)
        self.write_cmd(0x12)
        self.write_cmd(0x81)
        self.write_cmd(0xFF)
        self.write_cmd(0xD9)
        self.write_cmd(0x1F)
        self.write_cmd(0xDB)
        self.write_cmd(0x40)
        self.write_cmd(0xA4)
        self.write_cmd(0xA6)
        self.write_cmd(0xAF)
        self.fill(0)
        self.show()

    def show(self):
        for page in range(self.pages):
            self.write_cmd(0xB0 + page)
            self.write_cmd(0x02)
            self.write_cmd(0x10)
            start = page * self.width
            end = start + self.width
            self.write_data(self.buffer[start:end])
