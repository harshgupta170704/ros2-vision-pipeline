#!/usr/bin/env python3
"""
Dummy USB Camera Node
---------------------
Reads an image or video file from disk and publishes it at 30 Hz on the
'/image_raw' topic, mimicking the behaviour of the real usb_cam package.

ROS 2 Parameters
    source_path (str): Absolute path to an image (.jpg/.png) or video
                       (.mp4/.avi) file.  If left empty the node generates
                       a colour test pattern instead.
"""

import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge


class DummyUsbCamNode(Node):
    """Publishes frames from a local image/video file at 30 Hz."""

    def __init__(self):
        super().__init__('dummy_usb_cam')

        # --------------- parameters ---------------
        self.declare_parameter('source_path', '')
        self.declare_parameter('publish_rate', 30.0)
        self.declare_parameter('topic_name', 'image_raw')

        source_path = self.get_parameter('source_path').get_parameter_value().string_value
        publish_rate = self.get_parameter('publish_rate').get_parameter_value().double_value
        topic_name = self.get_parameter('topic_name').get_parameter_value().string_value

        # --------------- publisher ---------------
        self.publisher_ = self.create_publisher(Image, topic_name, 10)
        self.bridge = CvBridge()

        # --------------- source handling ---------------
        self.cap = None
        self.static_frame = None

        if source_path:
            # Try opening as video first
            self.cap = cv2.VideoCapture(source_path)
            if not self.cap.isOpened():
                # Fall back to a static image
                img = cv2.imread(source_path)
                if img is not None:
                    self.static_frame = img
                    self.get_logger().info(
                        f'Loaded static image from: {source_path}')
                else:
                    self.get_logger().warn(
                        f'Could not open source: {source_path}. '
                        'Falling back to test pattern.')
                    self.static_frame = self._generate_test_pattern()
                self.cap = None
            else:
                self.get_logger().info(
                    f'Opened video source: {source_path}')
        else:
            self.get_logger().info(
                'No source_path provided – using generated test pattern.')
            self.static_frame = self._generate_test_pattern()

        # --------------- timer ---------------
        timer_period = 1.0 / publish_rate
        self.timer = self.create_timer(timer_period, self._timer_callback)
        self.get_logger().info(
            f'Publishing on /{topic_name} at {publish_rate} Hz')

    # ------------------------------------------------------------------
    @staticmethod
    def _generate_test_pattern() -> np.ndarray:
        """Create a 640×480 colour-bar test pattern (BGR)."""
        height, width = 480, 640
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        colours = [
            (0, 0, 255),    # Red
            (0, 165, 255),  # Orange
            (0, 255, 255),  # Yellow
            (0, 255, 0),    # Green
            (255, 0, 0),    # Blue
            (130, 0, 75),   # Indigo
            (238, 130, 238) # Violet
        ]
        bar_w = width // len(colours)
        for i, colour in enumerate(colours):
            x_start = i * bar_w
            x_end = (i + 1) * bar_w if i < len(colours) - 1 else width
            frame[:, x_start:x_end] = colour

        # Overlay text
        cv2.putText(frame, 'DUMMY USB CAM', (120, 250),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.8, (255, 255, 255), 3,
                    cv2.LINE_AA)
        return frame

    # ------------------------------------------------------------------
    def _timer_callback(self):
        """Read a frame and publish it."""
        if self.cap is not None:
            ret, frame = self.cap.read()
            if not ret:
                # Loop the video
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret, frame = self.cap.read()
                if not ret:
                    self.get_logger().error('Failed to read from video source.')
                    return
        else:
            frame = self.static_frame

        if frame is None:
            return

        msg = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'camera_frame'
        self.publisher_.publish(msg)

    # ------------------------------------------------------------------
    def destroy_node(self):
        if self.cap is not None:
            self.cap.release()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = DummyUsbCamNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
