from setuptools import find_packages, setup

package_name = 'smayaautonomous'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch',
            [
                'launch/obstacle_avoidance.launch.py',
                'launch/robot_hardware.launch.py',
                'launch/mapping.launch.py',
                'launch/navigation.launch.py',
            ]),
        ('share/' + package_name + '/config',
            ['config/nav2_params.yaml']),
    ],
    install_requires=['setuptools', 'pyserial', 'PyYAML'],
    zip_safe=True,
    maintainer='smaya',
    maintainer_email='shivgupta3635@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'teleop = smayaautonomous.teleop:main',
            'motor_driver = smayaautonomous.motor_driver:main',
            'obstacle_avoidance = smayaautonomous.obstacle_avoidance:main',
            'record_route = smayaautonomous.record_route:main',
            'navigate_route = smayaautonomous.navigate_route:main',
            'robot_eyes = smayaautonomous.robot_eyes:main',
        ],
    },
)
