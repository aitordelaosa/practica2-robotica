# Práctica 2: parte 1, tareas 1 a 4

El lanzador `launch/Parte1_Tarea1.launch.py` inicia la cámara con `usb_cam`
y muestra la imagen original con `rqt_image_view`. Las imágenes se publican
en `/usb_cam/image_raw`.

## Estructura del paquete

```text
practica_2/
  launch/
    Parte1_Tarea1.launch.py
  practica_2/
    __init__.py
  resource/
    practica_2
  package.xml
  setup.py
  setup.cfg
  README.md
```

El paquete también incluye `practica_2/Parte1_Tarea2.py`, que guarda diez
imágenes distintas, `launch/Parte1_Tarea3.launch.py`, que abre el calibrador,
y `practica_2/Parte1_Tarea4.py`, que corrige la distorsión.

`setup.py` instala los lanzadores y registra los dos ejecutables. El archivo
`resource/practica_2` es el marcador vacío que utiliza ROS para encontrarlo.
El lanzador utiliza los nodos de ROS existentes para publicar y mostrar las
imágenes.

## Conectar la cámara en Windows

Con Docker Desktop abierto, conecta la HD USB Camera a WSL desde PowerShell:

```powershell
wsl -d Ubuntu-24.04 -u root --exec /usr/sbin/modprobe uvcvideo
& "$env:ProgramFiles\usbipd-win\usbipd.exe" attach --wsl --hardware-id 32e4:0577
```

Si aparece `already attached`, la cámara ya está conectada. El identificador
`32e4:0577` corresponde a la HD USB Camera utilizada en esta práctica.
Puedes consultar los dispositivos con:

```powershell
& "$env:ProgramFiles\usbipd-win\usbipd.exe" list
```

Mantén la cámara en el mismo puerto USB durante la ejecución.

## Arrancar el contenedor del original

La copia y el original utilizan la misma cámara y los mismos puertos del
escritorio. Si la copia está en marcha, detén su contenedor antes de iniciar
el original. Desde una PowerShell situada en la raíz del espacio de trabajo:

```powershell
cd "practica2-robotica copy"
docker compose -f docker-compose.yml -f docker-compose.camara.yml stop desktop
cd "..\practica2-robotica"
docker compose -f docker-compose.yml -f docker-compose.camara.yml up -d --build desktop
.\lab.bat terminal
```

Si la copia ya está detenida, entra directamente en `practica2-robotica` y
ejecuta las dos últimas órdenes. El archivo `docker-compose.camara.yml`
comparte `/dev/video0` con el servicio `desktop`.

## Compilar y ejecutar la tarea 1

Dentro del contenedor, cuando aparezca `laboratorio@...`:

```bash
cd /home/laboratorio/ros_workspace
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install --packages-select practica_2
source install/setup.bash
ros2 launch practica_2 Parte1_Tarea1.launch.py
```

Deja abierta esa terminal. Abre `http://localhost:6081` en el navegador con
la contraseña `laboratorio`. En el visor selecciona `/usb_cam/image_raw`.
Pulsa `Ctrl+C` en la terminal para detener la cámara y el visor.

## Parámetros disponibles

| Argumento | Valor inicial | Para qué sirve |
| --- | --- | --- |
| `dispositivo` | `/dev/video0` | Cámara que se va a utilizar. |
| `ancho` | `640` | Anchura de la imagen en píxeles. |
| `alto` | `480` | Altura de la imagen en píxeles. |
| `formato_pixel` | `mjpeg2rgb` | Convierte el vídeo MJPEG de la cámara a RGB. |
| `frecuencia` | `10.0` | Imágenes publicadas por segundo. |
| `mostrar` | `true` | Abre la ventana del visor. |

Por ejemplo, para publicar sin abrir el visor:

```bash
ros2 launch practica_2 Parte1_Tarea1.launch.py mostrar:=false
```

Los valores iniciales se han utilizado con la HD USB Camera conectada a WSL.
Si el nodo de la cámara termina tras un corte de conexión, el lanzador intenta
abrirlo de nuevo cada dos segundos. Para recuperarlo, el dispositivo debe
volver a estar disponible como `/dev/video0`.

## Preparar las tareas 2, 3 y 4

Los Dockerfiles incluyen las dependencias de las cuatro tareas. Si reutilizas
una imagen anterior, instala lo que falta dentro del contenedor:

```bash
sudo apt-get update
sudo apt-get install -y ros-jazzy-camera-calibration python3-yaml
```

Después de compilar el paquete, comprueba los ejecutables:

```bash
ros2 pkg executables practica_2
```

Deben aparecer `Parte1_Tarea2` y `Parte1_Tarea4`. Mantén la tarea 1 activa
durante las demás tareas: todas reciben sus imágenes sin abrir otra cámara.
En cada terminal nueva del contenedor ejecuta:

```bash
cd /home/laboratorio/ros_workspace
source /opt/ros/jazzy/setup.bash
source install/setup.bash
```

## Tarea 2: guardar diez imágenes diferentes

En una segunda terminal del contenedor:

```bash
ros2 run practica_2 Parte1_Tarea2
```

Mueve un objeto o cambia la escena. El nodo guarda diez capturas en
`imagenes_practica_2/FECHA_HORA/imagen_01.png` hasta `imagen_10.png` y termina.
La comparación usa cambios en píxeles: una escena quieta puede dejar el nodo
esperando. `Ctrl+C` lo detiene y conserva las capturas parciales.

## Tarea 3: calibrar con un tablero

Cuenta las esquinas interiores del tablero y mide el lado de un cuadrado.
El tablero de esta ejecución tiene 10 por 7 cuadrados (9 por 6 esquinas
interiores), con un lado de 2 mm según la medida indicada:

```bash
ros2 launch practica_2 Parte1_Tarea3.launch.py esquinas:=9x6 lado_cuadrado:=0.002
```

Sustituye ambos valores si tu tablero tiene otras medidas. Muestra el tablero
completo, muévelo por los bordes de la imagen, cambia la distancia e inclínalo.
Cuando se active **CALIBRATE**, púlsalo, espera al cálculo y pulsa **SAVE**.
Guarda el resultado en el directorio compartido:

```bash
mkdir -p calibracion
cp /tmp/calibrationdata.tar.gz calibracion/calibrationdata.tar.gz
tar -xOf calibracion/calibrationdata.tar.gz ost.yaml > calibracion/camara.yaml
```

Puedes cerrar el calibrador después de guardar. La tarea 4 lee el YAML
directamente; no necesita pulsar **COMMIT**. Conserva la misma cámara,
resolución y enfoque que durante la calibración.

## Tarea 4: mostrar y publicar la imagen corregida

Con la tarea 1 activa y desde la raíz del workspace:

```bash
ros2 run practica_2 Parte1_Tarea4
```

El nodo lee `calibracion/camara.yaml`, abre las ventanas **Imagen original**
e **Imagen corregida** y publica `/usb_cam/image_rect`. Pulsa `q`, `Esc`
o `Ctrl+C` para detenerlo.

Para elegir otro archivo o ejecutar sin ventanas:

```bash
ros2 run practica_2 Parte1_Tarea4 --ros-args \
  -p archivo_calibracion:=/home/laboratorio/ros_workspace/calibracion/camara.yaml \
  -p mostrar:=false
```

En `ros_workspace/calibracion/` están el YAML y el archivo de calibración
guardados el 3 de diciembre de 2026 con imágenes de 640x480 y 68 muestras
del tablero. Estos datos sustituyen la calibración anterior que se había
recuperado de la copia. Para repetir la medición, ejecuta la tarea 3 y guarda
el nuevo resultado.
