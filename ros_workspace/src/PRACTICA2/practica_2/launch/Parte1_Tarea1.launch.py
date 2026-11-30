"""Parte 1, tarea 1: publicar con usb_cam y mostrar la imagen original."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description() -> LaunchDescription:
    """Mantiene cámara, imágenes y servicios en el espacio /usb_cam."""
    camara = Node(
        package='usb_cam',
        executable='usb_cam_node_exe',
        namespace='usb_cam',
        name='camara',
        output='screen',
        # Si se pierde la conexión USB, vuelve a iniciar la cámara.
        respawn=True,
        respawn_delay=2.0,
        parameters=[{
            'video_device': LaunchConfiguration('dispositivo'),
            'image_width': ParameterValue(
                LaunchConfiguration('ancho'), value_type=int),
            'image_height': ParameterValue(
                LaunchConfiguration('alto'), value_type=int),
            'pixel_format': LaunchConfiguration('formato_pixel'),
            'framerate': ParameterValue(
                LaunchConfiguration('frecuencia'), value_type=float),
            'io_method': 'mmap',
            'frame_id': 'camara_usb',
            'camera_name': 'camara_usb',
        }],
    )
    visor = Node(
        package='rqt_image_view',
        executable='rqt_image_view',
        name='visor_imagen_original',
        arguments=['/usb_cam/image_raw'],
        condition=IfCondition(LaunchConfiguration('mostrar')),
    )
    return LaunchDescription([
        DeclareLaunchArgument('dispositivo', default_value='/dev/video0'),
        DeclareLaunchArgument('ancho', default_value='640'),
        DeclareLaunchArgument('alto', default_value='480'),
        DeclareLaunchArgument('formato_pixel', default_value='mjpeg2rgb'),
        DeclareLaunchArgument('frecuencia', default_value='10.0'),
        DeclareLaunchArgument('mostrar', default_value='true'),
        camara,
        visor,
    ])
