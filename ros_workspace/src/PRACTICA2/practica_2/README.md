# Práctica 2: parte 1

En esta parte usamos una cámara para ver imágenes, guardar diez fotos,
calibrar la cámara y corregir la imagen.

## Reparto del trabajo

Este reparto se basa en los commits del repositorio.

| Usuario de GitHub | Tareas | Qué ha hecho |
| --- | --- | --- |
| `aitordelaosa` | 1 y 4, ejecución y comprobaciones | Preparó el paquete de la práctica y la cámara. Creó el programa que corrige las imágenes. Ejecutó y comprobó el funcionamiento. |
| `nicKo-22` | 2 y 3 | Creó el programa que guarda diez imágenes diferentes y el archivo que abre el calibrador de la cámara. |
| `ignacioDeusto` | Entorno base | Preparó el entorno original con ROS 2, Docker y las herramientas del laboratorio. |

## Preparar el entorno

Abre Docker Desktop y conecta la cámara USB. Estos comandos son para la
**HD USB Camera** que hemos usado en Windows.

Abre PowerShell en la carpeta `practica2-robotica` y ejecuta:

```powershell
wsl -d Ubuntu-24.04 -u root --exec /usr/sbin/modprobe uvcvideo
& "$env:ProgramFiles\usbipd-win\usbipd.exe" attach --wsl --hardware-id 32e4:0577
docker compose -f docker-compose.yml -f docker-compose.camara.yml up -d --build desktop
.\lab.bat terminal
```

Si aparece `already attached`, la cámara ya está conectada a WSL.

Ahora estás dentro del contenedor. Prepara el paquete:

```bash
cd /home/laboratorio/ros_workspace
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install --packages-select practica_2
source install/setup.bash
```

## Tarea 1: ver la imagen de la cámara

```bash
ros2 launch practica_2 Parte1_Tarea1.launch.py
```

Abre [el escritorio](http://localhost:6081) en el navegador.
La contraseña es `laboratorio`. En el visor elige `/usb_cam/image_raw`.

**Deja esta tarea funcionando durante las tareas 2, 3 y 4.**

## Abrir otra terminal

Para cada tarea siguiente, abre otra PowerShell en `practica2-robotica`
y entra al contenedor:

```powershell
.\lab.bat terminal
```

Dentro, ejecuta estos comandos antes de empezar la tarea:

```bash
cd /home/laboratorio/ros_workspace
source /opt/ros/jazzy/setup.bash
source install/setup.bash
```

## Tarea 2: guardar diez imágenes diferentes

```bash
ros2 run practica_2 Parte1_Tarea2
```

Mueve el tablero o cambia la escena para que las imágenes sean diferentes.
Se guardan en `ros_workspace/imagenes_practica_2/`, en una carpeta nueva
para cada ejecución. El programa termina al guardar las diez imágenes.

## Tarea 3: calibrar la cámara

Esta tarea calcula los datos que necesitamos para corregir la imagen.
Antes de empezar, comprueba que el tablero se ve completo y enfocado.

El tablero usado tiene **10×7 cuadrados**, es decir, **9×6 esquinas
interiores**. Hemos usado un lado de **2 mm**, que son `0.002` metros.
Si tu tablero tiene otras medidas, cambia estos valores:

```bash
ros2 launch practica_2 Parte1_Tarea3.launch.py esquinas:=9x6 lado_cuadrado:=0.002
```

1. Mueve el tablero a los lados, arriba y abajo.
2. Acércalo, aléjalo e inclínalo sin sacarlo de la imagen.
3. Cuando se active **CALIBRATE**, púlsalo y espera.
4. Pulsa **SAVE** para guardar la calibración.

Después, guarda los archivos en la carpeta de la práctica desde otra terminal:

```bash
mkdir -p calibracion
cp /tmp/calibrationdata.tar.gz calibracion/calibrationdata.tar.gz
tar -xOf calibracion/calibrationdata.tar.gz ost.yaml > calibracion/camara.yaml
```

Ya puedes cerrar el calibrador. No hace falta pulsar **COMMIT**.

## Tarea 4: ver la imagen corregida

Usa la misma cámara, resolución y enfoque que en la tarea 3:

```bash
ros2 run practica_2 Parte1_Tarea4
```

El programa usa `calibracion/camara.yaml` y abre dos ventanas:
**Imagen original** e **Imagen corregida**. También envía la imagen
corregida a `/usb_cam/image_rect`.

Pulsa `q` o `Esc` en una ventana para cerrar esta tarea.
Para parar una tarea desde su terminal, pulsa `Ctrl+C`.

## Resultado guardado

La calibración actual se hizo con imágenes de **640×480** y **68 muestras**.
Los datos están en `ros_workspace/calibracion/camara.yaml` y la copia
completa en `ros_workspace/calibracion/calibrationdata.tar.gz`.
