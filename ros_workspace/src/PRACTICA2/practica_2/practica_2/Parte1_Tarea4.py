"""Parte 1, tarea 4: corregir las imágenes con la calibración guardada."""

from pathlib import Path
from typing import Optional

import cv2
import numpy as np
import rclpy
import yaml
from cv_bridge import CvBridge, CvBridgeError
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image

# Cada modelo necesita un número concreto de valores de distorsión.
MODELOS_DISTORSION = {
    'plumb_bob': (4, 5),
    'rational_polynomial': (8, 12, 14),
}


class CalibracionCamara:
    """Lee los datos de la tarea 3 y los usa para corregir una imagen."""

    def __init__(self, archivo: str) -> None:
        """Carga el YAML que genera camera_calibration al pulsar SAVE."""
        ruta = Path(archivo).expanduser()
        with ruta.open(encoding='utf-8') as fichero:
            datos = yaml.safe_load(fichero)
        if not isinstance(datos, dict):
            raise ValueError('El archivo de calibración no contiene datos.')
        try:
            self.ancho: int = datos['image_width']
            self.alto: int = datos['image_height']
            modelo = datos['distortion_model']
            self.matriz_camara = np.array(
                datos['camera_matrix']['data'], dtype=np.float64
            ).reshape(3, 3)
            self.coeficientes = np.array(
                datos['distortion_coefficients']['data'], dtype=np.float64
            ).reshape(-1)
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(
                'Faltan datos o hay valores incorrectos en la calibración.'
            ) from error

        if (type(self.ancho) is not int or type(self.alto) is not int
                or self.ancho <= 0 or self.alto <= 0):
            raise ValueError('El ancho y el alto deben ser enteros positivos.')
        if (not isinstance(modelo, str) or modelo not in MODELOS_DISTORSION
                or self.coeficientes.size not in MODELOS_DISTORSION[modelo]):
            raise ValueError('El modelo de distorsión no es compatible.')
        if (not np.isfinite(self.matriz_camara).all()
                or not np.isfinite(self.coeficientes).all()
                or self.matriz_camara[0, 0] <= 0
                or self.matriz_camara[1, 1] <= 0
                or not np.allclose(self.matriz_camara[2], [0, 0, 1])):
            raise ValueError('Los valores de la calibración no son válidos.')

    def corregir(self, imagen: np.ndarray) -> np.ndarray:
        """Quita la distorsión sin cambiar el tamaño de la imagen."""
        alto, ancho = imagen.shape[:2]
        # Usar otra resolución con estos datos daría una corrección errónea.
        if (ancho, alto) != (self.ancho, self.alto):
            raise ValueError(
                f'Imagen de {ancho}x{alto}; la calibración requiere '
                f'{self.ancho}x{self.alto}. Usa la resolución de la tarea 3.')
        return cv2.undistort(
            imagen, self.matriz_camara, self.coeficientes)


class CorrectorImagenes(Node):
    """Recibe imágenes de ROS, las corrige y publica el resultado."""

    def __init__(self) -> None:
        """Prepara el archivo, los topics y las ventanas de OpenCV."""
        super().__init__('corrector_imagenes')
        archivo = self.declare_parameter(
            'archivo_calibracion', 'calibracion/camara.yaml').value
        self.calibracion = CalibracionCamara(archivo)
        self.mostrar: bool = self.declare_parameter('mostrar', True).value
        topic_entrada = self.declare_parameter(
            'topic_imagen', '/usb_cam/image_raw').value
        topic_salida = self.declare_parameter(
            'topic_corregido', '/usb_cam/image_rect').value
        self.finalizar: bool = False
        self.bridge = CvBridge()
        self.publicador = self.create_publisher(
            Image, topic_salida, qos_profile_sensor_data)
        self.create_subscription(
            Image, topic_entrada, self._callback_imagen,
            qos_profile_sensor_data)
        self.get_logger().info(f'Calibración: {Path(archivo).resolve()}')
        self.get_logger().info(f'Imagen corregida: {topic_salida}')
        if self.mostrar:
            self.get_logger().info('Pulsa q o Esc en una ventana para salir.')

    def _callback_imagen(self, mensaje: Image) -> None:
        """Convierte con cv_bridge y aplica la corrección de OpenCV."""
        try:
            original = self.bridge.imgmsg_to_cv2(
                mensaje, desired_encoding='bgr8')
            corregida = self.calibracion.corregir(original)
            salida = self.bridge.cv2_to_imgmsg(corregida, encoding='bgr8')
            # La imagen corregida corresponde al mismo instante y cámara.
            salida.header = mensaje.header
            self.publicador.publish(salida)
            if self.mostrar:
                cv2.imshow('Imagen original', original)
                cv2.imshow('Imagen corregida', corregida)
                self.finalizar = cv2.waitKey(1) & 0xFF in (27, ord('q'))
        except (CvBridgeError, cv2.error, ValueError) as error:
            self.get_logger().warning(
                f'No se pudo corregir la imagen: {error}',
                throttle_duration_sec=5.0)

    def destroy_node(self) -> bool:
        """Cierra las ventanas antes de liberar el nodo de ROS."""
        if self.mostrar:
            cv2.destroyAllWindows()
        return super().destroy_node()


def main(args: Optional[list[str]] = None) -> int:
    """Procesa imágenes hasta pulsar q, Esc o Ctrl+C."""
    rclpy.init(args=args)
    nodo: Optional[CorrectorImagenes] = None
    try:
        nodo = CorrectorImagenes()
        while rclpy.ok() and not nodo.finalizar:
            rclpy.spin_once(nodo, timeout_sec=0.1)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    except (OSError, ValueError, yaml.YAMLError, cv2.error) as error:
        rclpy.logging.get_logger('corrector_imagenes').error(str(error))
        return 1
    finally:
        if nodo is not None:
            nodo.destroy_node()
        rclpy.try_shutdown()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
