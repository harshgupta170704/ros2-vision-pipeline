from setuptools import find_packages, setup

package_name = 'dummy_usb_cam'

setup(
    name=package_name,
    version='1.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='user',
    maintainer_email='user@example.com',
    description='Dummy USB camera node that reads an image/video from disk and publishes at 30Hz.',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'dummy_usb_cam_node = dummy_usb_cam.dummy_usb_cam_node:main',
        ],
    },
)
