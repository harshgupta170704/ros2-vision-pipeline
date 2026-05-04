#!/usr/bin/env python3
"""
Launch file for the image_conversion pipeline.

Launches:
    1. dummy_usb_cam_node  – publishes camera frames on a configurable topic
    2. image_conversion_node – converts frames and publishes on an output topic

Launch arguments (configurable from CLI):
    input_image_topic  – topic the camera publishes on  (default: image_raw)
    output_image_topic – topic the converter publishes on (default: image_converted)
    source_path        – path to an image/video for dummy_usb_cam (default: '' → test pattern)

Example:
    ros2 launch image_conversion image_conversion.launch.py \
        input_image_topic:=my_camera/image_raw \
        output_image_topic:=my_camera/image_converted \
        source_path:=/home/user/sample.mp4
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    # ---- launch arguments ----
    input_topic_arg = DeclareLaunchArgument(
        'input_image_topic',
        default_value='image_raw',
        description='Topic name for the raw camera images.',
    )
    output_topic_arg = DeclareLaunchArgument(
        'output_image_topic',
        default_value='image_converted',
        description='Topic name for the converted output images.',
    )
    source_path_arg = DeclareLaunchArgument(
        'source_path',
        default_value='',
        description='Path to an image or video file for dummy_usb_cam '
                    '(leave empty to use test pattern).',
    )

    # ---- nodes ----
    dummy_usb_cam_node = Node(
        package='dummy_usb_cam',
        executable='dummy_usb_cam_node',
        name='dummy_usb_cam',
        output='screen',
        parameters=[{
            'source_path': LaunchConfiguration('source_path'),
            'publish_rate': 30.0,
            'topic_name': LaunchConfiguration('input_image_topic'),
        }],
    )

    image_conversion_node = Node(
        package='image_conversion',
        executable='image_conversion_node',
        name='image_conversion',
        output='screen',
        parameters=[{
            'input_image_topic': LaunchConfiguration('input_image_topic'),
            'output_image_topic': LaunchConfiguration('output_image_topic'),
        }],
    )

    return LaunchDescription([
        input_topic_arg,
        output_topic_arg,
        source_path_arg,
        dummy_usb_cam_node,
        image_conversion_node,
    ])
