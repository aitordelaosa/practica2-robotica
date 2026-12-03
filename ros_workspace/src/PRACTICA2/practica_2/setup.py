from glob import glob

from setuptools import find_packages, setup

package_name = 'practica_2'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(),
    data_files=[
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml', 'README.md']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Estudiante',
    maintainer_email='estudiante@example.com',
    description='Ingesta, calibración y corrección de imágenes de una cámara',
    license='Apache-2.0',
    entry_points={'console_scripts': [
        'Parte1_Tarea2 = practica_2.Parte1_Tarea2:main',
        'Parte1_Tarea4 = practica_2.Parte1_Tarea4:main',
    ]},
)
