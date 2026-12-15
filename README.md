# 🤖 Vision-Based Voice and Text Command Control of a Robotic System Using Natural Language Processing

**Undergraduate Thesis | Mechatronics Engineering | RUET | 2026**

A bilingual Bengali-English robotic system integrating Natural Language Processing (NLP), Automatic Speech Recognition (ASR), and Computer Vision for natural human-robot interaction.

---

## 📌 Project Overview

This project presents the design and implementation of a vision-based, voice- and text-controlled mobile robotic system capable of understanding Bengali, English, and code-switched commands.

The system integrates multilingual natural language understanding, speech recognition, and visual perception to interpret human instructions and interact with objects in its environment.

A robotic manipulator is mounted on a four-wheel mobile robotic platform. Users can communicate with the robot through voice or text commands, enabling mobile navigation and object manipulation tasks.

The main objective is to investigate how multilingual natural language understanding and computer vision can be integrated into a practical robotic system for human-robot interaction.

## 🏗️ System Architecture

The proposed system follows a modular architecture in which speech processing, natural language understanding, visual perception, command processing, and embedded hardware control work together.

### Processing Pipeline

1. **User Input:** The user provides a command in Bengali, English, or code-switched language through voice or text.
2. **Speech Recognition:** Voice input is converted into text through the ASR module.
3. **Natural Language Understanding:** The fine-tuned MuRIL model identifies the intended robotic command.
4. **Visual Perception:** YOLO-based object detection processes camera input to identify relevant objects.
5. **Command Processing:** Language understanding and visual information are used to determine the intended robotic action.
6. **Robot Communication:** Structured commands are transmitted from the host computer to the ESP32.
7. **Actuation:** The mobile platform and robotic manipulator execute the corresponding actions.

### System Architecture Diagram

```mermaid
flowchart TD
    A[User] --> B[Voice / Text Input]

    B --> C[Speech Recognition - ASR]
    C --> D[MuRIL-based Natural Language Understanding]

    B -->|Text Input| D

    E[Camera Input] --> F[YOLO Object Detection]

    D --> G[Command Processing]
    F --> G

    G --> H[Python Robot Controller]
    H --> I[Serial Communication]
    I --> J[ESP32 Controller]

    J --> K[Four-Wheel Mobile Robot]
    J --> L[Robotic Manipulator]
```

**Safety note:** The current implementation includes a software-based voice stop command. It is processed through the speech-recognition and NLP pipeline before the stop command is sent to the ESP32. It is not an independent hardware emergency-stop circuit.

## ⚙️ Hardware Components

| Component | Function |
|---|---|
| ESP32 | Embedded hardware control |
| Four DC motors | Mobile robot locomotion |
| Motor driver | DC motor control |
| Servo motors | Robotic manipulator actuation |
| PCA9685 | Servo motor control interface |
| MG996 servos | Robotic arm movement |
| Camera | Visual input and object detection |
| Laptop / Host Computer | NLP, speech processing, and computer vision |

The ESP32 handles actuator control, while computationally intensive NLP and computer vision operations run on the host computer.

## 💻 Software and Technologies

| Technology | Application |
|---|---|
| Python | Main application development |
| PyTorch | Deep learning implementation |
| Hugging Face Transformers | NLP model implementation |
| MuRIL | Bengali-English command understanding |
| Vosk | Speech recognition |
| YOLOv8 / YOLO11 | Object detection experiments |
| OpenCV | Image processing and camera input |
| MiDaS | Depth estimation module |
| ESP32 / Arduino IDE | Embedded robotic control |
| PCA9685 | Servo control interface |

## 🧠 Natural Language Understanding

A major contribution of this project is the investigation of multilingual and code-switched robotic command understanding, particularly for Bengali and English.

The MuRIL transformer model is used to understand user instructions and classify them into predefined robotic command intents.

### BengaliRoboNLP Dataset

A dataset named **BengaliRoboNLP** was developed for evaluating Bengali-English robotic command understanding.

| Property | Description |
|---|---|
| Dataset name | BengaliRoboNLP |
| Languages | Bengali, English, and code-switched |
| Total utterances | 1,872 |
| Number of speakers | 24 |
| Intent categories | 5 |
| Application | Robotic command understanding |

### Model Evaluation

The experiments compared several approaches:

- Rule-Based Classification
- TF-IDF with Logistic Regression
- DistilBERT
- Multilingual BERT (mBERT)
- MuRIL

**Reported MuRIL performance:**

| Evaluation Metric | Score |
|---|---:|
| Weighted F1-score | **0.9292** |
| Code-switched F1-score | **0.9598** |

These results demonstrate the effectiveness of MuRIL for the evaluated Bengali-English robotic command dataset.

## 👁️ Computer Vision

The computer vision module processes camera input to identify objects relevant to robotic interaction.

YOLO-based object detection models were investigated and evaluated using a custom visual dataset.

### Dataset Organization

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

### Experimental Results

The computer vision experiments included YOLOv8 and YOLO11 models.

The reported YOLOv8m evaluation results improved as follows:

| Metric | Initial | Improved |
|---|---:|---:|
| mAP@50 | 0.964 | **0.976** |
| mAP@50–95 | 0.599 | **0.658** |

These values represent experimental model evaluation results and should not be interpreted as guaranteed performance in every real-world environment.

## 📂 Repository Structure

```text
Vision-Based-Robotic-System-Thesis/
│
├── Thesis/
│   └── Thesis Book.pdf
│
├── Thesis_project_Code/
│   ├── esp32/
│   │   └── esp32_robot.ino
│   │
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

**Note:** The thesis PDF is shown using its original filename. If you rename it, update this entry and the thesis link accordingly.

## 🚀 Installation and Setup

### Prerequisites

- Python 3.10 or a compatible Python environment
- Git
- ESP32 development environment
- Camera connected to the host computer
- Required robotic hardware
- Trained model files and speech-recognition model assets

### 1. Clone the Repository

```bash
git clone https://github.com/Krisna-paul/Vision-Based-Robotic-System-Thesis.git

cd Vision-Based-Robotic-System-Thesis
```

### 2. Navigate to the Project Code

```bash
cd Thesis_project_Code
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the System

Before running the application:

1. Check the configuration settings in `config.py`.
2. Configure the camera and model paths.
3. Obtain and place the required trained model files in their configured locations.
4. Configure the speech-recognition model paths.
5. Verify ESP32 serial communication settings.
6. Connect the motor driver and servo controller.
7. Verify power supply and common ground connections.

Model weights and other large assets may need to be obtained separately. Check the project configuration and code-level README for the expected paths.

### 6. Run the Application

```bash
python main.py
```

Successful execution requires the appropriate model assets, configured devices, dependencies, and connected robotic hardware.

## 📊 Dataset Availability

The associated voice and vision datasets are hosted separately on Hugging Face.

**Dataset Repository:**

[BengaliRoboNLP-Robotic-Vision](https://huggingface.co/datasets/Krisna34/BengaliRoboNLP-Robotic-Vision)

The dataset repository contains:

- Bengali-English voice recordings for robotic command research.
- Annotated images for object detection experiments.
- Training, validation, and testing subsets for the vision dataset.

Access and redistribution are subject to the dataset repository's availability and applicable permissions.

## 🔬 Research Contributions

The main contributions of this undergraduate thesis include:

- Development of a Bengali-English voice- and text-controlled robotic system.
- Investigation of multilingual and code-switched robotic command understanding using MuRIL.
- Development and evaluation of the BengaliRoboNLP dataset.
- Integration of natural language understanding with visual object detection.
- Development of a mobile robotic platform with a robotic manipulator.
- Implementation of an embedded control architecture using ESP32.
- Evaluation of NLP and computer vision models for human-robot interaction.

## 🔭 Limitations and Future Work

The current system provides a foundation for multilingual human-robot interaction. Several areas can be explored further:

- Improving speech recognition performance under noisy conditions.
- Enhancing generalization to unseen speakers and commands.
- Improving real-time object detection and visual perception.
- Developing more robust object localization and manipulation.
- Improving robot motion control and safety mechanisms.
- Integrating more advanced robotic planning and control.
- Extending the system toward dynamic and unstructured environments.

## 🎓 Thesis Information

| Field | Details |
|---|---|
| **Thesis Title** | Vision Based Voice and Text Command Control of Robotic System Using Natural Language Processing |
| **Author** | Krisna Chandra Paul |
| **Co-author** | Tanjim Samad Swapnil |
| **Department** | Mechatronics Engineering |
| **Institution** | Rajshahi University of Engineering & Technology (RUET), Bangladesh |
| **Year** | 2026 |
| **Thesis Supervisor** | Robiul Islam Sarkar |

The complete undergraduate thesis manuscript is available in the `Thesis/` directory.

## 📖 Citation

If you refer to this project in academic work, please cite the associated undergraduate thesis:

```text
Krisna Chandra Paul, Tanjim Samad Swapnil.
"Vision Based Voice and Text Command Control of Robotic
System Using Natural Language Processing."

Undergraduate Thesis, Department of Mechatronics Engineering,
Rajshahi University of Engineering & Technology (RUET),
Bangladesh, 2026.
```

## 👨‍💻 Author

**Krisna Chandra Paul**

Mechatronics Engineering Graduate  
Rajshahi University of Engineering & Technology (RUET)

- **GitHub:** [Krisna-paul](https://github.com/Krisna-paul)
- **Hugging Face:** [Krisna34](https://huggingface.co/Krisna34)
- **LinkedIn:** [Krisna Chandra Paul](https://www.linkedin.com/in/krisna-paul-2861832b/)

---

*This repository documents the implementation, experiments, and research associated with the undergraduate thesis project.*
