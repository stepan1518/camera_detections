class TrafficLightColorName:
    def __init__(self, color_name):
        self.color_name = color_name
    def get_name(self):
        return self.color_name

class RED(TrafficLightColorName):
    def __init__(self):
        super().__init__('RED')
class GREEN(TrafficLightColorName):
    def __init__(self):
        super().__init__('GREEN')
class YELLOW(TrafficLightColorName):
    def __init__(self):
        super().__init__('YELLOW')
class OFF(TrafficLightColorName):
    def __init__(self):
        super().__init__('OFF')

class TrafficLightColor:
    RED = RED()
    GREEN = GREEN()
    YELLOW = YELLOW()
    OFF = OFF()