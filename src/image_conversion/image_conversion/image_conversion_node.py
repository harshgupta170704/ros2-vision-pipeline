#!/usr/bin/env python3
"""
Image Conversion Node
---------------------
Subscribes to a colour camera image topic, optionally converts it to
greyscale, and republishes the result.

The conversion mode is toggled via a ``std_srvs/SetBool`` service:
    * **request.data = True**  → Mode 1 – Greyscale output
    * **request.data = False** → Mode 2 – Colour output (passthrough)

ROS 2 Parameters
    input_image_topic  (str): Topic to subscribe to  (default: ``image_raw``)
    output_image_topic (str): Topic to publish on     (default: ``image_converted``)
"""

import cv2
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_srvs.srv import SetBool
from cv_bridge import CvBridge


class ImageConversionNode(Node):
    """Converts camera images between colour and greyscale via a service."""

    def __init__(self):
        super().__init__('image_conversion')

        # --------------- parameters ---------------
        self.declare_parameter('input_image_topic', 'image_raw')
        self.declare_parameter('output_image_topic', 'image_converted')

        input_topic = (
            self.get_parameter('input_image_topic')
            .get_parameter_value()
            .string_value
        )
        output_topic = (
            self.get_parameter('output_image_topic')
            .get_parameter_value()
            .string_value
        )

        # --------------- state ---------------
        # True  → Mode 1 (Greyscale)
        # False → Mode 2 (Colour / passthrough)
        self.greyscale_mode: bool = False

        self.bridge = CvBridge()

        # --------------- subscriber ---------------
        self.subscription = self.create_subscription(
            Image,
            input_topic,
            self._image_callback,
            10,
        )

        # --------------- publisher ---------------
        self.publisher_ = self.create_publisher(Image, output_topic, 10)

        # --------------- service ---------------
        self.srv = self.create_service(
            SetBool,
            'set_conversion_mode',
            self._set_mode_callback,
        )

        self.get_logger().info(
            f'image_conversion node started.\n'
            f'  Subscribing to : /{input_topic}\n'
            f'  Publishing to  : /{output_topic}\n'
            f'  Service        : /set_conversion_mode\n'
            f'  Current mode   : {"Greyscale" if self.greyscale_mode else "Colour"}'
        )

    # ------------------------------------------------------------------
    def _set_mode_callback(
        self,
        request: SetBool.Request,
        response: SetBool.Response,
    ) -> SetBool.Response:
        """
        Handle mode-change service calls.

        request.data = True  → Mode 1 (Greyscale)
        request.data = False → Mode 2 (Colour)
        """
        self.greyscale_mode = request.data

        if self.greyscale_mode:
            mode_str = 'Greyscale (Mode 1)'
        else:
            mode_str = 'Colour (Mode 2)'

        response.success = True
        response.message = f'Conversion mode set to: {mode_str}'
        self.get_logger().info(response.message)
        return response

    # ------------------------------------------------------------------
    def _image_callback(self, msg: Image):
        """Process each incoming image and publish the result."""
        try:
            # Convert ROS Image → OpenCV BGR
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().error(f'cv_bridge conversion failed: {e}')
            return

        if self.greyscale_mode:
            # Convert BGR → Greyscale
            grey = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
            out_msg = self.bridge.cv2_to_imgmsg(grey, encoding='mono8')
        else:
            # Passthrough (colour)
            out_msg = self.bridge.cv2_to_imgmsg(cv_image, encoding='bgr8')

        # Preserve the original header (timestamp + frame_id)
        out_msg.header = msg.header
        self.publisher_.publish(out_msg)


def main(args=None):
    rclpy.init(args=args)
    node = ImageConversionNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
