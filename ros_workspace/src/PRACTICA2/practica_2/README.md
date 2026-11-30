# Práctica 2 parte 1 tarea 1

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

`setup.py` instala el lanzador y registra el paquete. El archivo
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
