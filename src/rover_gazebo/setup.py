from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'rover_gazebo'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name, ['bridge.yaml']),
        ('share/' + package_name + '/launch', glob('launch/*')),
        ('share/' + package_name, ['world.sdf']),

    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='rushinlosthisbrain',
    maintainer_email='rushingosalia@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
        ],
    },
)
