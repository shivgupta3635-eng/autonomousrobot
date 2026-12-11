"""Full-screen animated idle eyes for the robot's HDMI display."""

import math
import time
import tkinter as tk


BACKGROUND = '#07101b'
FACE_FILL = '#0b1a28'
FACE_RIM = '#1a4358'
EYE_OUTLINE = '#4bdcff'
EYE_SHADOW = '#15394c'
EYE_WHITE = '#d8f8ff'
IRIS = '#20bde0'
PUPIL = '#061b2b'
HIGHLIGHT = '#ffffff'
CHEEK = '#176078'
MOUTH_GLOW = '#1d6277'
MOUTH = '#77eeff'
STATUS = '#77a9bd'


class RobotEyes:
    """Render a responsive, animated robot face in a borderless window."""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title('Smaya Robot Eyes')
        self.root.configure(bg=BACKGROUND)
        self.root.attributes('-fullscreen', True)
        self.root.bind('<Escape>', self._close)
        self.root.bind('<KeyPress-q>', self._close)
        self.root.bind('<KeyPress-Q>', self._close)

        self.canvas = tk.Canvas(
            self.root,
            bg=BACKGROUND,
            highlightthickness=0,
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.started_at = time.monotonic()
        self.root.after(100, self._animate)

    def run(self):
        """Start the display event loop."""
        self.root.mainloop()

    def _close(self, _event):
        self.root.destroy()

    def _animate(self):
        self._draw()
        self.root.after(40, self._animate)

    def _draw(self):
        self.canvas.delete('all')
        width = max(self.canvas.winfo_width(), 1)
        height = max(self.canvas.winfo_height(), 1)
        center_x = width / 2
        center_y = height * 0.43
        eye_width = min(width * 0.29, height * 0.38)
        eye_height = min(height * 0.53, width * 0.32)
        spacing = min(width * 0.075, eye_width * 0.22)

        face_width = min(width * 0.78, height * 1.32)
        face_top = height * 0.05
        face_bottom = height * 0.95
        face_left = center_x - face_width / 2
        face_right = center_x + face_width / 2
        self.canvas.create_oval(
            face_left,
            face_top,
            face_right,
            face_bottom,
            fill=FACE_FILL,
            outline=FACE_RIM,
            width=max(2, int(min(width, height) * 0.008)),
        )
        self.canvas.create_oval(
            face_left + width * 0.012,
            face_top + height * 0.018,
            face_right - width * 0.012,
            face_bottom - height * 0.018,
            fill='',
            outline='#102c3b',
            width=max(1, int(min(width, height) * 0.003)),
        )

        elapsed = time.monotonic() - self.started_at
        gaze_x = math.sin(elapsed * 0.42) * 0.16
        gaze_y = math.sin(elapsed * 0.71) * 0.035
        blink = self._blink_amount(elapsed)
        eye_height *= 1.0 - 0.94 * blink

        for side in (-1, 1):
            eye_x = center_x + side * (eye_width + spacing) / 2
            self._draw_eye(
                eye_x,
                center_y,
                eye_width,
                eye_height,
                gaze_x,
                gaze_y,
                blink,
            )

        cheek_y = height * 0.66
        cheek_radius = max(3, min(width, height) * 0.012)
        cheek_offset = min(face_width * 0.34, width * 0.31)
        for side in (-1, 1):
            cheek_x = center_x + side * cheek_offset
            self.canvas.create_oval(
                cheek_x - cheek_radius,
                cheek_y - cheek_radius,
                cheek_x + cheek_radius,
                cheek_y + cheek_radius,
                fill=CHEEK,
                outline='',
            )

        mouth_width = min(width * 0.22, height * 0.42)
        mouth_top = height * 0.71
        smile_depth = height * 0.045
        mouth_points = (
            center_x - mouth_width / 2,
            mouth_top,
            center_x - mouth_width * 0.25,
            mouth_top + smile_depth * 0.72,
            center_x,
            mouth_top + smile_depth,
            center_x + mouth_width * 0.25,
            mouth_top + smile_depth * 0.72,
            center_x + mouth_width / 2,
            mouth_top,
        )
        self.canvas.create_line(
            *mouth_points,
            fill=MOUTH_GLOW,
            width=max(8, int(height * 0.025)),
            smooth=True,
            splinesteps=24,
            capstyle=tk.ROUND,
            joinstyle=tk.ROUND,
        )
        self.canvas.create_line(
            *mouth_points,
            fill=MOUTH,
            width=max(3, int(height * 0.009)),
            smooth=True,
            splinesteps=24,
            capstyle=tk.ROUND,
            joinstyle=tk.ROUND,
        )

        self.canvas.create_text(
            center_x,
            height * 0.87,
            text='SMAYA  //  READY',
            fill=STATUS,
            font=('TkDefaultFont', max(12, int(height * 0.025)), 'bold'),
        )

    def _draw_eye(
        self,
        center_x,
        center_y,
        width,
        height,
        gaze_x,
        gaze_y,
        blink,
    ):
        left = center_x - width / 2
        right = center_x + width / 2
        top = center_y - height / 2
        bottom = center_y + height / 2
        pad = min(width, height) * 0.035

        self.canvas.create_oval(
            left - pad,
            top - pad,
            right + pad,
            bottom + pad,
            fill=EYE_SHADOW,
            outline=EYE_OUTLINE,
            width=max(2, int(width * 0.025)),
        )
        self.canvas.create_oval(
            left + pad * 2,
            top + pad * 2,
            right - pad * 2,
            bottom - pad * 2,
            fill=EYE_WHITE,
            outline='',
        )

        if blink < 0.78:
            iris_radius = min(width, height) * 0.23
            iris_x = center_x + gaze_x * width
            iris_y = center_y + gaze_y * height
            self.canvas.create_oval(
                iris_x - iris_radius,
                iris_y - iris_radius,
                iris_x + iris_radius,
                iris_y + iris_radius,
                fill=IRIS,
                outline='',
            )
            pupil_radius = iris_radius * 0.59
            self.canvas.create_oval(
                iris_x - pupil_radius,
                iris_y - pupil_radius,
                iris_x + pupil_radius,
                iris_y + pupil_radius,
                fill=PUPIL,
                outline='',
            )
            shine_radius = pupil_radius * 0.24
            self.canvas.create_oval(
                iris_x - pupil_radius * 0.34 - shine_radius,
                iris_y - pupil_radius * 0.38 - shine_radius,
                iris_x - pupil_radius * 0.34 + shine_radius,
                iris_y - pupil_radius * 0.38 + shine_radius,
                fill=HIGHLIGHT,
                outline='',
            )

    @staticmethod
    def _blink_amount(elapsed):
        phase = elapsed % 4.8
        if 3.8 <= phase < 3.94:
            return (phase - 3.8) / 0.14
        if 3.94 <= phase < 4.08:
            return 1.0 - (phase - 3.94) / 0.14
        return 0.0


def main():
    """Run the robot's idle face display."""
    RobotEyes().run()
