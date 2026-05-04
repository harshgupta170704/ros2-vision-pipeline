# 🤖 ros2-vision-pipeline

> Real-time ROS 2 image processing pipeline with runtime greyscale/colour switching via service calls.

[![ROS 2](https://img.shields.io/badge/ROS_2-Humble%20|%20Iron%20|%20Jazzy-blue?logo=ros&logoColor=white)](https://docs.ros.org/)
[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?logo=python&logoColor=white)](https://python.org)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.x-5C3EE8?logo=opencv&logoColor=white)](https://opencv.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 📋 Overview

A modular ROS 2 workspace that demonstrates core robotics software patterns — **pub/sub messaging**, **service-based control**, **launch orchestration**, and **real-time image processing** using OpenCV and cv_bridge.

### Architecture

```
┌──────────────────┐     /image_raw      ┌───────────────────┐    /image_converted     ┌──────────────┐
│  dummy_usb_cam   │──────────────────►  │ image_conversion  │───────────────────────► │  Subscribers │
│  (Camera Mock)   │  sensor_msgs/Image  │  (Converter Node) │   sensor_msgs/Image     │  (rqt, etc.) │
└──────────────────┘                     └─────────┬─────────┘                         └──────────────┘
                                                   │
                                          /set_conversion_mode
                                          std_srvs/SetBool
                                                   │
                                         ┌─────────┴─────────┐
                                         │   Service Client   │
                                         │  (CLI / your node) │
                                         └───────────────────┘
```

### Key Features

- **🎨 Runtime Mode Switching** — Toggle between greyscale and colour output without restarting nodes
- **📷 Flexible Camera Input** — Works with real USB cameras (`usb_cam`) or the included mock node
- **⚙️ Fully Parameterised** — All topics are configurable via launch arguments
- **🚀 Single Launch File** — One command spins up the entire pipeline

---

## 🗂 Workspace Structure

```
ros2-vision-pipeline/
├── README.md
└── src/
    ├── dummy_usb_cam/                    # Mock camera publisher
    │   ├── dummy_usb_cam/
    │   │   ├── __init__.py
    │   │   └── dummy_usb_cam_node.py     # Reads image/video or generates test pattern
    │   ├── resource/
    │   ├── package.xml
    │   ├── setup.cfg
    │   └── setup.py
    └── image_conversion/                 # Image conversion + launch
        ├── image_conversion/
        │   ├── __init__.py
        │   └── image_conversion_node.py  # Core conversion logic
        ├── launch/
        │   └── image_conversion.launch.py
        ├── resource/
        ├── package.xml
        ├── setup.cfg
        └── setup.py
```

---

## 🔧 Prerequisites

| Dependency | Install Command (Ubuntu) |
|---|---|
| ROS 2 Humble+ | [Official install guide](https://docs.ros.org/en/humble/Installation.html) |
| cv_bridge | `sudo apt install ros-humble-cv-bridge` |
| std_srvs | `sudo apt install ros-humble-std-srvs` |
| OpenCV | `sudo apt install python3-opencv` |

---

## 🚀 Quick Start

### Build

```bash
cd ros2-vision-pipeline
colcon build --symlink-install
source install/setup.bash
```

### Launch

```bash
ros2 launch image_conversion image_conversion.launch.py
```

### Switch Modes

```bash
# Greyscale (Mode 1)
ros2 service call /set_conversion_mode std_srvs/srv/SetBool "{data: true}"

# Colour (Mode 2)
ros2 service call /set_conversion_mode std_srvs/srv/SetBool "{data: false}"
```

### Visualise

```bash
ros2 run rqt_image_view rqt_image_view /image_converted
```

---

## ⚙️ Configuration

### Launch Arguments

| Argument | Default | Description |
|---|---|---|
| `input_image_topic` | `image_raw` | Topic the camera publishes on |
| `output_image_topic` | `image_converted` | Topic the converter publishes on |
| `source_path` | `""` *(test pattern)* | Path to a local image or video file |

**Example with custom settings:**

```bash
ros2 launch image_conversion image_conversion.launch.py \
    input_image_topic:=camera/image_raw \
    output_image_topic:=camera/image_converted \
    source_path:=/path/to/sample.mp4
```

### Node Parameters

#### `dummy_usb_cam`

| Parameter | Type | Default | Description |
|---|---|---|---|
| `source_path` | `string` | `""` | Path to image/video; empty → test pattern |
| `publish_rate` | `double` | `30.0` | Publishing frequency in Hz |
| `topic_name` | `string` | `image_raw` | Output topic name |

#### `image_conversion`

| Parameter | Type | Default | Description |
|---|---|---|---|
| `input_image_topic` | `string` | `image_raw` | Input subscription topic |
| `output_image_topic` | `string` | `image_converted` | Output publishing topic |

### Service Interface

| Service | Type | Request | Response |
|---|---|---|---|
| `/set_conversion_mode` | `std_srvs/SetBool` | `data: true` → Greyscale, `data: false` → Colour | `success: true`, `message: "Conversion mode set to: ..."` |

---

## 🔌 Using with Real `usb_cam`

If you have the [`usb_cam`](https://github.com/ros-drivers/usb_cam) package installed:

```bash
# Terminal 1 — real camera
ros2 run usb_cam usb_cam_node_exe

# Terminal 2 — conversion node
ros2 run image_conversion image_conversion_node \
    --ros-args -p input_image_topic:=/image_raw \
               -p output_image_topic:=/image_converted
```

---

## 🛠 Tech Stack

- **ROS 2** — Middleware for inter-process communication (pub/sub, services)
- **Python 3** — Node implementation
- **OpenCV** — Image processing (BGR ↔ Greyscale conversion)
- **cv_bridge** — ROS ↔ OpenCV image format bridge
- **sensor_msgs** — Standard ROS image message types
- **std_srvs** — Standard ROS service types (`SetBool`)

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
