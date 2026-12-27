Projekt NiODSR sem7 2026
https://github.com/Konstanty-K/ros2-proj-sem7.git

# TurtleBot3 Vision Teleop (ROS 2 Jazzy + Docker)

System wizyjnego sterowania robotem **TurtleBot3** w **ROS 2 Jazzy** (symulacja **Gazebo Harmonic** lub fizyczny robot). Obsługuje dwa tryby sterowania z kamery USB (`/dev/video0`):
- **ArUco (`DICT_4X4_50`)** — tryb domyślny z pasem martwym (*deadzone* ±40 px) i mechanizmem *fail-closed* (brak markera = `STOP`).
- **Kliknięcie myszą (LPM/PPM)** — tryb zapasowy.

Komendy prędkości są publikowane jako `geometry_msgs/msg/TwistStamped` na topic `/cmd_vel` z pętli timera `10 Hz` (niezależnie od FPS kamery).

## Wymagania (host Linux)

- Docker (`docker` dostępny bez `sudo` lub uruchomiony z odpowiednimi uprawnieniami)
- Serwer X11 (`xhost`) do wyświetlania okien Gazebo i OpenCV
- Kamera USB/wbudowana pod `/dev/video0`

## Uruchomienie (Plug-and-Play)

Z głównego katalogu repozytorium:

```bash
./docker/run.sh
```

Przy pierwszym uruchomieniu skrypt automatycznie zbuduje obraz `tb3_vision_control:jazzy` (wraz z kompilacją paczki `colcon build`), a następnie uruchomi `usb_cam`, Gazebo z TurtleBotem oraz `aruco_controller`.

### Tryby uruchamiania na prezentację

| Scenariusz | Komenda na hoście |
|---|---|
| **Domyślny (ArUco + Gazebo)** | `./docker/run.sh` |
| **Sterowanie kliknięciem myszy + Gazebo** | `./docker/run.sh use_aruco:=false` |
| **Fizyczny robot / test bez Gazebo** | `./docker/run.sh use_sim:=false` |
| **Zmiana prędkości liniowej (np. 0.3 m/s)** | `./docker/run.sh linear_speed:=0.3` |
| **Przebudowanie obrazu po zmianach w kodzie** | `./docker/run.sh --build` |
| **Tryb deweloperski (powłoka + mount `src/`)** | `./docker/run.sh --dev --shell` |

## Obsługa w trakcie działania

### Tryb ArUco (domyślny)
1. Wygeneruj znacznik ze słownika **`4x4 (50)`** (np. ID `0`) z wyraźnym **białym marginesem** wokół czarnej ramki (przy wyświetlaniu na telefonie zmniejsz jasność do ~35–40%).
2. Pokaż znacznik do kamery:
   - **Powyżej szarego pasa (*deadzone*)** → jazda do przodu (`FORWARD`).
   - **Wewnątrz szarego pasa** → zatrzymanie (`STOP`).
   - **Poniżej szarego pasa** → jazda do tyłu (`BACKWARD`).
   - **Zasłonięcie / wyjście z kadru** → natychmiastowy `STOP` (*fail-closed*).
   - **Spacja** w aktywnym oknie OpenCV → wymuszony `STOP`.

### Tryb myszy (`use_aruco:=false`)
- **LPM powyżej żółtej linii** → `FORWARD`
- **LPM poniżej żółtej linii** → `BACKWARD`
- **PPM lub Spacja** → `STOP`

## Wyłączanie systemu

1. W terminalu, z którego uruchomiono `./docker/run.sh`, naciśnij raz **`Ctrl+C`** — węzeł wysyła zerową prędkość (`STOP`), zamyka okna OpenCV/Gazebo, a kontener usuwa się automatycznie (`--rm`).
2. W razie zawieszenia procesu z innego terminala:
   ```bash
   docker rm -f tb3_vision_dev
   ```

## Struktura projektu

- `docker/Dockerfile`, `docker/entrypoint.sh`, `docker/run.sh` — środowisko ROS 2 Jazzy + Gazebo Harmonic + OpenCV/ArUco w trybie plug-and-play.
- `ros2_ws/src/tb3_vision_control/tb3_vision_control/base_vision_node.py` — klasa bazowa obsługująca `/image_raw`, `/cmd_vel` (`TwistStamped`, 10 Hz), HUD i bezpieczne zamykanie.
- `ros2_ws/src/tb3_vision_control/tb3_vision_control/aruco_controller.py` — detekcja znaczników `DICT_4X4_50` (dziedziczy po `BaseVisionNode`).
- `ros2_ws/src/tb3_vision_control/tb3_vision_control/vision_controller.py` — sterowanie kliknięciem myszy.
- `ros2_ws/src/tb3_vision_control/launch/vision_teleop.launch.py` — plik uruchomieniowy spinający kamerę, symulację i przełącznik kontrolera.