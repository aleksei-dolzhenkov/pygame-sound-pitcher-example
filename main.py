import sys

import numpy as np
import pygame
import soundfile as sf
from scipy.signal import resample

# Constants
WINDOW_WIDTH = 640
WINDOW_HEIGHT = 480
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)

# Audio settings
CHUNK_SIZE = 256
CHANNELS = 1
SAMPLE_RATE = 16000


class PitchShifter:
    def __init__(self, audio_file):
        # Load the audio file
        self.audio_data, self.sample_rate = sf.read(audio_file)

        if len(self.audio_data.shape) > 1:
            self.audio_data = self.audio_data[:, 0]  # Convert to mono if stereo

        self.audio_len = len(self.audio_data)  # original length in samples
        self.audio_data = np.concatenate((self.audio_data, self.audio_data))
        self.position = 0
        self.pitch_shift = 1.0  # 1.0 is normal pitch
        self.volume = 0.5

    def get_next_chunk(self):
        if self.position >= self.audio_len:
            self.position -= self.audio_len

        # Get the next chunk
        samples = int(CHUNK_SIZE * self.pitch_shift)

        chunk = self.audio_data[self.position : self.position + samples]
        self.position += samples

        # Apply pitch shift
        if self.pitch_shift != 1.0:
            num_samples = int(samples / self.pitch_shift)
            chunk = resample(chunk, num_samples)

        vol = 65536 / 2 * self.volume
        return (chunk * vol).astype(np.uint16)


class AudioPlayer:
    def __init__(self, audio_file):
        self.pitch_shifter = PitchShifter(audio_file)
        self.channel = pygame.mixer.Channel(0)
        self.playing = False

    def start(self):
        self.playing = True

    def stop(self):
        self.playing = False

    def update(self):
        if self.playing:
            while not self.channel.get_queue():
                chunk = self.pitch_shifter.get_next_chunk()
                sound = pygame.sndarray.make_sound(chunk)
                self.channel.queue(sound)

    def set_pitch(self, pitch):
        self.pitch_shifter.pitch_shift = pitch

    def set_volume(self, volume):
        self.pitch_shifter.volume = volume


def main():
    # Initialize Pygame
    pygame.mixer.init(frequency=SAMPLE_RATE, channels=CHANNELS)
    pygame.init()

    # Set up the display
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Real-time Pitch Shifter")

    # Font setup
    font = pygame.font.Font(None, 36)

    # Create audio player
    audio_player = AudioPlayer("eng2.wav")
    audio_player.start()

    # Main game loop
    clock = pygame.time.Clock()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEMOTION:
                # Map vertical mouse position to pitch
                # Top of screen = 2.0 pitch (higher)
                # Bottom of screen = 0.5 pitch (lower)
                mouse_x, mouse_y = pygame.mouse.get_pos()
                pitch = 2.0 - (mouse_y / WINDOW_HEIGHT) * 1.5
                audio_player.set_pitch(pitch)

                audio_player.set_volume(mouse_x / WINDOW_WIDTH)

        # Clear screen
        screen.fill(WHITE)

        # Update audio
        audio_player.update()

        # Draw pitch indicator
        pitch = audio_player.pitch_shifter.pitch_shift
        indicator_text = f"Pitch: {pitch:.2f}x"
        text_surface = font.render(indicator_text, True, BLACK)
        screen.blit(text_surface, (10, 10))  # Draw volume indicator
        volume = audio_player.pitch_shifter.volume
        volume_text = f"Volume: {volume:.2f}"
        volume_surface = font.render(volume_text, True, BLACK)
        screen.blit(volume_surface, (10, 50))

        # Update display
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()
