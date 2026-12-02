"""Parte 1, tarea 3: abrir el calibrador de cámara de ROS 2."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    """Usa las imágenes de la tarea 1 y las medidas del tablero real."""
    calibrador = Node(
        package='camera_calibration',
        executable='cameracalibrator',
        name='calibrador_camara',
        output='screen',
        arguments=[
            '--size', LaunchConfiguration('esquinas'),
            '--square', LaunchConfiguration('lado_cuadrado'),
            '--camera_name', 'camara_usb',
            '--no-service-check',
        ],
        remappings=[
            ('image', LaunchConfiguration('topic_imagen')),
            ('camera/set_camera_info', '/usb_cam/set_camera_info'),
        ],
    )
    return LaunchDescription([
        DeclareLaunchArgument(
            'esquinas', description='Esquinas interiores: columnas x filas.'),
        DeclareLaunchArgument(
            'lado_cuadrado', description='Lado de un cuadrado, en metros.'),
        DeclareLaunchArgument(
            'topic_imagen', default_value='/usb_cam/image_raw'),
        calibrador,
    ])
