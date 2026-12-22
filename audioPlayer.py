
import sys
import os

from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtWidgets import *


def fmt(ms):
    sec = ms // 1000
    return f"{sec // 60:02}:{sec % 60:02}"


class AudioDemo(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Pink Audio Player")
        self.setFixedSize(400, 250)

        self.player = QMediaPlayer()
        self.audio = QAudioOutput()
        self.player.setAudioOutput(self.audio)

        self.tracks = []
        self.index = -1

        layout = QVBoxLayout()

        self.open_btn = QPushButton("Открыть файл")
        self.open_btn.clicked.connect(self.open_file)

        self.tracks_btn = QPushButton("Мои треки")
        self.tracks_btn.clicked.connect(self.open_tracks_window)

        self.time_label = QLabel("00:00 / 00:00")
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(0, 0)
        self.slider.sliderMoved.connect(self.player.setPosition)

        controls = QHBoxLayout()

        self.prev_btn = QPushButton("⏮")
        self.play_btn = QPushButton("▶")
        self.next_btn = QPushButton("⏭")
        self.stop_btn = QPushButton("⏹")

        self.prev_btn.clicked.connect(self.prev)
        self.play_btn.clicked.connect(self.toggle)
        self.next_btn.clicked.connect(self.next)
        self.stop_btn.clicked.connect(self.stop)

        controls.addWidget(self.prev_btn)
        controls.addWidget(self.play_btn)
        controls.addWidget(self.next_btn)
        controls.addWidget(self.stop_btn)

        volume_layout = QHBoxLayout()

        volume_label = QLabel("Громкость")

        self.volume = QSlider(Qt.Orientation.Horizontal)
        self.volume.setRange(0, 100)
        self.volume.setValue(50)
        self.volume.valueChanged.connect(
            lambda v: self.audio.setVolume(v / 100)
        )

        volume_layout.addWidget(volume_label)
        volume_layout.addWidget(self.volume)

        layout.addWidget(self.open_btn)
        layout.addWidget(self.tracks_btn)
        layout.addWidget(self.time_label)
        layout.addWidget(self.slider)
        layout.addLayout(controls)
        layout.addLayout(volume_layout)

        self.setLayout(layout)

        self.player.positionChanged.connect(self.on_position)
        self.player.durationChanged.connect(self.on_duration)
        self.player.playbackStateChanged.connect(self.on_state)

    def open_tracks_window(self):
        self.tracks_window.show()

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Выбрать аудио", "",
            "Audio Files (*.mp3 *.wav *.ogg *.flac *.m4a)"
        )

        if path:
            self.tracks = [path]
            self.index = 0
            self.load_file(path)

    def load_file(self, path):
        self.player.setSource(QUrl.fromLocalFile(path))
        self.player.play()

    def toggle(self):
        if self.index == -1:
            return

        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
        else:
            self.player.play()

    def stop(self):
        self.player.stop()

    def next(self):
        if self.tracks:
            self.index = (self.index + 1) % len(self.tracks)
            self.load_file(self.tracks[self.index])

    def prev(self):
        if self.tracks:
            self.index = (self.index - 1) % len(self.tracks)
            self.load_file(self.tracks[self.index])

    def on_position(self, position):
        self.slider.setValue(position)
        self.time_label.setText(
            f"{fmt(position)} / {fmt(self.player.duration())}"
        )

    def on_duration(self, duration):
        self.slider.setRange(0, duration)

    def on_state(self, state):
        if state == QMediaPlayer.PlaybackState.PlayingState:
            self.play_btn.setText("⏸")
        else:
            self.play_btn.setText("▶")


class TracksWindow(QWidget):
    def __init__(self, player_window):
        super().__init__()

        self.setWindowTitle("Мои треки")
        self.setFixedSize(350, 400)

        self.player_window = player_window

        layout = QVBoxLayout()

        self.list_widget = QListWidget()

        self.add_btn = QPushButton("Добавить треки")
        self.add_btn.clicked.connect(self.add_files)

        layout.addWidget(self.list_widget)
        layout.addWidget(self.add_btn)

        self.setLayout(layout)

        self.list_widget.itemDoubleClicked.connect(self.play_selected)

    def add_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Выбрать аудио", "",
            "Audio Files (*.mp3 *.wav *.ogg *.flac *.m4a)"
        )

        for path in files:
            self.player_window.tracks.append(path)
            self.list_widget.addItem(os.path.basename(path))

        if self.player_window.index == -1 and files:
            self.player_window.index = 0
            self.player_window.load_file(files[0])

    def play_selected(self, item):
        index = self.list_widget.row(item)
        self.player_window.index = index
        self.player_window.load_file(
            self.player_window.tracks[index]
        )


class AuthWindow(QDialog):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Вход и регистрация")
        self.setFixedSize(320, 250)
        self.setModal(True)

        layout = QVBoxLayout()

        title = QLabel("привет")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.login = QLineEdit()
        self.login.setPlaceholderText("Логин")

        self.password = QLineEdit()
        self.password.setPlaceholderText("Пароль")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)

        register_btn = QPushButton("Зарегистрироваться")
        login_btn = QPushButton("Войти")

        register_btn.clicked.connect(self.register)
        login_btn.clicked.connect(self.login_user)

        layout.addWidget(title)
        layout.addWidget(self.login)
        layout.addWidget(self.password)
        layout.addWidget(register_btn)
        layout.addWidget(login_btn)

        self.setLayout(layout)

        self.player = AudioDemo()
        self.tracks = TracksWindow(self.player)
        self.player.tracks_window = self.tracks

        self.player.show()
        self.tracks.show()

        self.player.setEnabled(False)
        self.tracks.setEnabled(False)

    def register(self):
        login = self.login.text().strip()
        password = self.password.text()

        if not login or not password:
            QMessageBox.warning(self, "ошибочка", "заполни все")
            return

        if len(password) < 8:
            QMessageBox.warning(self, "ошибочка", "пароль не короче 8")
            return

        users = []

        if os.path.exists("users.txt"):
            with open("users.txt", "r", encoding="utf-8") as file:
                users = file.readlines()

        for user in users:
            if user.strip().split(":", 1)[0] == login:
                QMessageBox.warning(self, "ошибочка", "такой логин уже есть")
                return

        with open("users.txt", "a", encoding="utf-8") as file:
            file.write(login + ":" + password + "\n")

        QMessageBox.information(self, "есть же", "зарегался успешно")
        self.open_player()

    def login_user(self):
        login = self.login.text().strip()
        password = self.password.text()

        if not os.path.exists("users.txt"):
            QMessageBox.warning(self, "ошибочка", "зарегайся сначала")
            return

        with open("users.txt", "r", encoding="utf-8") as file:
            users = file.readlines()

        for user in users:
            saved_login, saved_password = user.strip().split(":", 1)

            if login == saved_login and password == saved_password:
                QMessageBox.information(self, "есть же", "вы вошли")
                self.open_player()
                return

        QMessageBox.warning(self, "ошибочка", "логин и пароль неверный")

    def open_player(self):
        self.player.setEnabled(True)
        self.tracks.setEnabled(True)
        self.accept()


style = """
QWidget {
    background-color: #FFF0F5;
    color: #713F52;
    font-size: 14px;
}

QLabel {
    color: #713F52;
}

QPushButton {
    background-color: #F4A7C5;
    color: white;
    border: none;
    border-radius: 12px;
    padding: 9px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #E88BB1;
}

QLineEdit {
    background-color: white;
    border: 2px solid #F4C2D7;
    border-radius: 10px;
    padding: 9px;
}

QListWidget {
    background-color: white;
    border: 2px solid #F4C2D7;
    border-radius: 10px;
}

QSlider::groove:horizontal {
    background: #F4C2D7;
    height: 6px;
}

QSlider::handle:horizontal {
    background: #E88BB1;
    width: 14px;
    margin: -5px 0;
    border-radius: 7px;
}
"""


app = QApplication(sys.argv)
app.setStyleSheet(style)

window = AuthWindow()
window.show()

sys.exit(app.exec())
