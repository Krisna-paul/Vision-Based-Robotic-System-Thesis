# Vision-Based Voice and Text Command Control of a Robotic System Using Natural Language Processing

**Undergraduate Thesis · Mechatronics Engineering · RUET · 2026**

A bilingual Bengali-English robotic system that combines natural language understanding, speech recognition, and computer vision for human-robot interaction.

[![GitHub](https://img.shields.io/badge/GitHub-Repository-181717?logo=github)](https://github.com/Krisna-paul/Vision-Based-Robotic-System-Thesis)
[![Hugging Face](https://img.shields.io/badge/Hugging%20Face-Dataset-FFD21E?logo=huggingface)](https://huggingface.co/datasets/Krisna34/BengaliRoboNLP-Robotic-Vision)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)

---

## Overview

This project presents a voice- and text-controlled mobile robotic system capable of understanding **Bengali, English, and code-switched commands**.

The system integrates three main capabilities:

- **Natural Language Understanding:** MuRIL interprets user commands and identifies the intended robotic action.
- **Speech Recognition:** Voice commands are converted into text for further processing.
- **Computer Vision:** YOLO-based object detection identifies relevant objects from camera input.

A robotic arm is mounted on a four-wheel mobile platform. The user can interact with the robot through voice or text, combining language-based commands with visual information to perform navigation and object-interaction tasks.

The system uses a host computer for NLP, speech processing, and computer vision, while an ESP32 handles low-level hardware control.

## System architecture

The system follows a modular processing pipeline:

```mermaid
flowchart TD
    A[User Input] --> B[Voice or Text]
    B --> C[Speech Recognition]
    C --> D[MuRIL-based NLU]
    B --> D

    E[Camera Input] --> F[YOLO Object Detection]

    D --> G[Command Processing]
    F --> G

    G --> H[ESP32 Controller]
    H --> I[Mobile Robot]
    H --> J[Robotic Arm]

    K[Emergency Stop] --> L[Direct Motor Stop]
```

**Processing flow**

1. The user provides a command through voice or text.
2. Voice input is converted into text by the speech recognition module.
3. MuRIL identifies the intended command.
4. The vision module detects relevant objects from camera input.
5. The command-processing module combines the available information.
6. Structured commands are sent to the ESP32.
7. The mobile platform and robotic arm execute the corresponding actions.

> [!IMPORTANT]
> Emergency-stop commands are designed to bypass the normal AI processing pipeline and trigger a direct motor-control stop.

## Hardware

| Component | Purpose |
|---|---|
| ESP32 | Main embedded control unit |
| Four DC motors | Mobile platform locomotion |
| Motor driver | DC motor control |
| Servo motors | Robotic arm actuation |
| PCA9685 | Servo control interface |
| MG996 servos | Arm movement |
| Camera | Visual input |
| Host computer | NLP, speech processing, and computer vision |

The ESP32 manages the actuators. Computationally intensive processing runs on the host computer.

## Software and technologies

| Technology | Application |
|---|---|
| Python | Main application |
| PyTorch / Transformers | Model implementation |
| MuRIL | Bengali-English command understanding |
| YOLOv8 / YOLO11 | Object detection experiments |
| OpenCV | Image processing and camera input |
| ESP32 / Arduino IDE | Embedded control |
| PCA9685 | Servo control interface |

## Natural language understanding

The NLP module focuses on understanding robotic commands expressed in Bengali, English, and code-switched language.

The **BengaliRoboNLP** dataset was developed for evaluating multilingual robotic command understanding.

### Dataset details

| Property | Description |
|---|---|
| Dataset | BengaliRoboNLP |
| Languages | Bengali, English, and code-switched |
| Utterances | 1,872 |
| Speakers | 24 |
| Intent categories | 5 |
| Application | Robotic command understanding |

### Model evaluation

The experiments compared the following approaches:

- Rule-based classification
- TF-IDF with Logistic Regression
- DistilBERT
- Multilingual BERT (mBERT)
- MuRIL

**Reported MuRIL results**

| Evaluation metric | Score |
|---|---:|
| Weighted F1-score | **0.9292** |
| Code-switched F1-score | **0.9598** |

These results highlight MuRIL's performance on the evaluated Bengali-English robotic command dataset.

## Computer vision

The vision module uses object detection to identify objects in the robot's environment.

YOLO-based models were investigated for detecting objects relevant to robotic interaction.

### Dataset organization

The visual dataset contains eight object classes and is organized into training, validation, and testing subsets.

```text
vision_dataset/
├── train/
│   ├── images/
│   └── labels/
├── valid/
│   ├── images/
│   └── labels/
└── test/
    ├── images/
    └── labels/
```

### Experimental results

The computer vision experiments included YOLOv8 and YOLO11 models.

The reported YOLOv8m results improved as follows:

| Metric | Initial | Improved |
|---|---:|---:|
| mAP@50 | 0.964 | **0.976** |
| mAP@50–95 | 0.599 | **0.658** |

These are experimental evaluation results and do not represent guaranteed performance in every real-world environment.

## Repository structure

```text
Vision-Based-Robotic-System-Thesis/
│
├── Thesis/
│   └── Thesis Book.pdf
│
├── Thesis_project_Code/
│   ├── esp32/
│   │   └── esp32_robot.ino
│   ├── README.md
│   ├── asr.py
│   ├── color_utils.py
│   ├── config.py
│   ├── depth.py
│   ├── main.py
│   ├── nlu.py
│   ├── requirements.txt
│   ├── robot_control.py
│   └── vision.py
│
└── README.md
```

## Getting started

### Prerequisites

- Python 3.10 or a compatible Python environment
- Git
- ESP32 development environment
- Camera connected to the host computer
- Required robotic hardware

### 1. Clone the repository

```bash
git clone https://github.com/Krisna-paul/Vision-Based-Robotic-System-Thesis.git

cd Vision-Based-Robotic-System-Thesis
```

### 2. Navigate to the code directory

```bash
cd Thesis_project_Code
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the system

Before running the application:

1. Review the settings in `config.py`.
2. Configure the camera and model paths.
3. Verify ESP32 serial communication settings.
4. Connect the motor driver and servo controller.
5. Check the power supply and common ground connections.

### 6. Run the application

```bash
python main.py
```

> [!NOTE]
> Running the complete system requires the appropriate model files, configured devices, and connected robotic hardware. Check the project configuration and source code for implementation-specific requirements.

## Dataset

The associated voice and vision datasets are hosted separately on Hugging Face.

**Dataset repository:**  
[BengaliRoboNLP-Robotic-Vision](https://huggingface.co/datasets/Krisna34/BengaliRoboNLP-Robotic-Vision)

The repository contains:

- Bengali-English voice recordings for robotic command research.
- Annotated images for object detection experiments.
- Training, validation, and testing subsets for the vision dataset.

Access and redistribution are subject to the dataset repository's availability and applicable permissions.

## Project contributions

The main contributions of this work include:

- Development of a Bengali-English voice- and text-controlled robotic system.
- Investigation of multilingual and code-switched robotic command understanding using MuRIL.
- Integration of natural language understanding with visual object detection.
- Development of a mobile robotic platform with a robotic arm.
- Implementation of an embedded control architecture using ESP32.
- Evaluation of NLP and computer vision models for human-robot interaction.

## Limitations and future work

Potential directions for further development include:

- Improving speech recognition under noisy conditions.
- Enhancing generalization to unseen speakers and commands.
- Improving real-time object detection and visual perception.
- Developing more robust object localization and manipulation.
- Integrating advanced robotic planning and control.
- Extending the system toward dynamic and unstructured environments.

## Thesis information

| Field | Details |
|---|---|
| Title | Vision Based Voice and Text Command Control of Robotic System Using Natural Language Processing |
| Author | Krisna Chandra Paul |
| Co-author | Tanjim Samad Swapnil |
| Department | Mechatronics Engineering |
| Institution | Rajshahi University of Engineering & Technology (RUET), Bangladesh |
| Year | 2026 |
| Supervisor | Robiul Islam Sarkar |

The complete undergraduate thesis is available in the `Thesis/` directory.

## Citation

If you refer to this project in academic work, please cite the associated undergraduate thesis:

```text
Krisna Chandra Paul, Tanjim Samad Swapnil.
"Vision Based Voice and Text Command Control
of Robotic System Using Natural Language Processing."

Undergraduate Thesis, Department of Mechatronics
Engineering, Rajshahi University of Engineering
& Technology (RUET), Bangladesh, 2026.
```

## Author

**Krisna Chandra Paul**  
Mechatronics Engineering Graduate  
Rajshahi University of Engineering & Technology (RUET)

- **GitHub:** [Krisna-paul](https://github.com/Krisna-paul)
- **Hugging Face:** [Krisna34](https://huggingface.co/Krisna34)
- **LinkedIn:** [Krisna Chandra Paul](https://www.linkedin.com/in/krisna-paul-2861832b/)

---

*This repository documents the implementation, experiments, and research associated with the undergraduate thesis project.*
