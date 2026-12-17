from machine import Pin


class Fan:
    
    def __init__(self, pin_number, on_threshold, off_threshold):
        self.relay = Pin(pin_number, Pin.OUT)
        self.relay.value(1)        
        self.on_threshold = on_threshold
        self.off_threshold = off_threshold
        self.is_on = False 

    def update(self, temperature):
       
        if not self.is_on and temperature > self.on_threshold:
            self.relay.value(0)      
            self.is_on = True
            print("Fan EIN (Temp > {} C)".format(self.on_threshold))
        elif self.is_on and temperature < self.off_threshold:
            self.relay.value(1)      
            self.is_on = False
            print("Fan AUS (Temp < {} C)".format(self.off_threshold))
        return self.is_on

    def status_bytes(self):
        return b"ON" if self.is_on else b"OFF"

    def status_text(self):
        return "ON" if self.is_on else "OFF"


