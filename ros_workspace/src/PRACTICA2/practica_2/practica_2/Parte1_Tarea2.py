"""Parte 1, tarea 2: recibir y guardar diez imágenes diferentes."""

from datetime import datetime
from math import isfinite
from pathlib import Path
from typing import Optional

import cv2
import numpy as np
import rclpy
from cv_bridge import CvBridge, CvBridgeError
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image

TOTAL_IMAGENES = 10
UMBRAL_DIFERENCIA = 2.0


class SuscriptorImagenes(Node):
    """Recibe el flujo de usb_cam y almacena diez capturas distintas."""

    def __init__(self) -> None:
        """Configura la suscripción, el filtro y una carpeta por ejecución."""
        super().__init__('suscriptor_imagenes')
        topic = self.declare_parameter(
            'topic_imagen', '/usb_cam/image_raw').value
        directorio = self.declare_parameter(
            'directorio_salida', 'imagenes_practica_2').value
        self.umbral = self.declare_parameter(
            'umbral_diferencia', UMBRAL_DIFERENCIA).value
        if not isfinite(self.umbral) or not 0 <= self.umbral < 255:
            raise ValueError('El umbral debe cumplir: 0 <= umbral < 255.')

        fecha = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        self.directorio = Path(directorio).expanduser() / fecha
        self.directorio.mkdir(parents=True)
        self.bridge = CvBridge()
        self._imagenes_guardadas: list[np.ndarray] = []
        self.create_subscription(
            Image, topic, self.callback_imagen, qos_profile_sensor_data)
        self.get_logger().info(f'Esperando imágenes en {topic}.')
        self.get_logger().info(
            f'Carpeta de capturas: {self.directorio.resolve()}')

    @property
    def completa(self) -> bool:
        """Indica que las diez imágenes ya se han guardado correctamente."""
        return len(self._imagenes_guardadas) == TOTAL_IMAGENES

    def _es_diferente(self, imagen: np.ndarray) -> bool:
        """Compara con todas las capturas para rechazar repeticiones."""
        for anterior in self._imagenes_guardadas:
            if imagen.shape != anterior.shape:
                continue
            # La diferencia media descarta pequeñas variaciones de ruido.
            diferencia = float(np.mean(cv2.absdiff(imagen, anterior)))
            if diferencia <= self.umbral:
                return False
        return True

    def callback_imagen(self, mensaje: Image) -> None:
        """Convierte con cv_bridge y guarda el siguiente frame diferente."""
        if self.completa:
            return
        try:
            imagen = self.bridge.imgmsg_to_cv2(
                mensaje, desired_encoding='bgr8')
        except CvBridgeError as error:
            self.get_logger().warning(f'Imagen descartada: {error}')
            return
        if not self._es_diferente(imagen):
            return

        numero = len(self._imagenes_guardadas) + 1
        ruta = self.directorio / f'imagen_{numero:02d}.png'
        if not cv2.imwrite(str(ruta), imagen):
            raise OSError(f'No se pudo guardar la imagen en {ruta}.')
        # Una copia evita depender del búfer del mensaje recibido por ROS.
        self._imagenes_guardadas.append(imagen.copy())
        self.get_logger().info(
            f'Guardada {numero}/{TOTAL_IMAGENES}: {ruta.name}')
        if self.completa:
            self.get_logger().info('Ingesta de diez imágenes completada.')


def main(args: Optional[list[str]] = None) -> None:
    """Atiende los mensajes hasta guardar diez capturas o recibir Ctrl+C."""
    rclpy.init(args=args)
    nodo = None
    try:
        nodo = SuscriptorImagenes()
        while rclpy.ok() and not nodo.completa:
            rclpy.spin_once(nodo, timeout_sec=0.2)
    except (KeyboardInterrupt, ExternalShutdownException):
        if nodo is not None and not nodo.completa:
            nodo.get_logger().warning(
                'Captura interrumpida; imágenes parciales.')
    finally:
        if nodo is not None:
            nodo.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
