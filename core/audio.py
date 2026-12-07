"""Короткие игровые звуки."""
import math
import array
import pygame

class SoundBank:
    def __init__(self):
        self.enabled = False
        self.sounds = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.enabled = True
            self.sounds = {
                "step": self._tone(180, 0.045, 0.10, end_freq=130),
                "coin": self._sequence([(740, .07), (1050, .11)], .16),
                "heal": self._sequence([(440, .08), (660, .08), (880, .12)], .15),
                "hit": self._tone(115, .12, .22, end_freq=65),
                "enemy_hit": self._tone(260, .08, .16, end_freq=120),
                "enemy_down": self._sequence([(330, .08), (220, .15)], .18),
                "trap": self._tone(85, .22, .25, end_freq=45),
                "door": self._sequence([(390, .08), (520, .08), (780, .16)], .14),
                "pickup": self._tone(520, .08, .13, end_freq=760),
            }
        except (pygame.error, RuntimeError):
            self.enabled = False

    def _tone(self, frequency, duration, volume, end_freq=None):
        rate = 22050
        count = max(1, int(rate * duration))
        samples = array.array('h')
        for i in range(count):
            progress = i / count
            freq = frequency if end_freq is None else frequency + (end_freq - frequency) * progress
            envelope = min(1.0, i / max(1, rate * .008)) * (1 - progress) ** 1.5
            value = int(32767 * volume * envelope * math.sin(2 * math.pi * freq * i / rate))
            samples.append(value)
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def _sequence(self, notes, volume):
        rate = 22050
        samples = array.array('h')
        for frequency, duration in notes:
            count = int(rate * duration)
            for i in range(count):
                envelope = min(1.0, i / max(1, rate * .008)) * (1 - i / count) ** 1.2
                samples.append(int(32767 * volume * envelope * math.sin(2 * math.pi * frequency * i / rate)))
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def play(self, name):
        if self.enabled and name in self.sounds:
            try:
                self.sounds[name].play()
            except pygame.error:
                pass
