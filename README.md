\# Vision-Based Voice and Text Command Control of a Robotic System Using Natural Language Processing



\*\*Undergraduate Thesis | Mechatronics Engineering | RUET | 2026\*\*



A bilingual Bengali-English robotic system that integrates speech and text command understanding with computer vision to enable natural human-robot interaction.



\\





\---



\## 1. Project Overview



This project presents a vision-based, voice- and text-controlled mobile robotic system designed to understand Bengali, English, and code-switched commands.



The system combines Natural Language Processing (NLP), Automatic Speech Recognition (ASR), and computer vision to interpret human instructions and interact with objects in the surrounding environment.



A six-degree-of-freedom (6-DOF) robotic arm is mounted on a four-wheel mobile robot. Users can issue commands through voice or text, allowing the robot to perform navigation and object manipulation tasks.



The main objective is to investigate how multilingual natural language understanding and visual perception can be integrated into a practical robotic platform.



\## 2. System Architecture



The system follows a modular architecture consisting of speech processing, natural language understanding, visual perception, command interpretation, and hardware control.



\### Processing pipeline



1\. \*\*User Input:\*\* The user provides a Bengali, English, or code-switched command through voice or text.

2\. \*\*Speech Recognition:\*\* Voice input is converted into text using the speech recognition module.

3\. \*\*Natural Language Understanding:\*\* The MuRIL-based NLP model identifies the intended robotic command.

4\. \*\*Visual Perception:\*\* YOLO-based object detection identifies relevant objects in the camera input.

5\. \*\*Command Integration:\*\* Language understanding and visual information are used to determine the intended action.

6\. \*\*Robot Control:\*\* Structured commands are transmitted to the ESP32 controller.

7\. \*\*Actuation:\*\* The mobile platform and robotic arm execute the corresponding movement.



\### System architecture diagram



```text

&#x20;         User

&#x20;          |

&#x20;    Voice / Text Input

&#x20;          |

&#x20;     Speech Recognition

&#x20;      (Voice Input)

&#x20;          |

&#x20;    Natural Language

&#x20;      Understanding

&#x20;        (MuRIL)

&#x20;          |

&#x20;          +-------------------+

&#x20;          |                   |

&#x20;     Command Intent       Camera Input

&#x20;          |                   |

&#x20;          |              Object Detection

&#x20;          |                (YOLO)

&#x20;          |                   |

&#x20;          +---------+---------+

&#x20;                    |

&#x20;             Command Processing

&#x20;                    |

&#x20;               ESP32 Control

&#x20;                    |

&#x20;         +----------+----------+

&#x20;         |                     |

&#x20;    Mobile Robot          Robotic Arm

&#x20;    (4-Wheel Base)           (5-DOF)

```



\*\*Safety consideration:\*\* Emergency-stop commands are designed to bypass the normal AI processing pipeline and trigger a direct motor-control stop.



\## 3. Hardware Components



| Component              | Function                                    |

| ---------------------- | ------------------------------------------- |

| ESP32                  | Main hardware control unit                  |

| Four DC motors         | Mobile robot locomotion                     |

| Motor driver           | DC motor control                            |

| Six servo motors       | Robotic arm movement                        |

| PCA9685                | Servo motor control                         |

| MG996 servos           | Robotic arm actuation                       |

| Camera                 | Visual input and object detection           |

| Laptop / Host Computer | NLP, speech processing, and computer vision |



The ESP32 handles actuator control, while computationally intensive NLP and computer vision operations run on the host computer.



\## 4. Software and Technologies



| Technology             | Application                           |

| ---------------------- | ------------------------------------- |

| Python                 | Main application development          |

| PyTorch / Transformers | NLP model implementation              |

| MuRIL                  | Bengali-English command understanding |

| YOLOv8 / YOLO11        | Object detection experiments          |

| OpenCV                 | Image processing and camera input     |

| ESP32 / Arduino IDE    | Embedded robotic control              |

| PCA9685                | Servo control interface               |



\## 5. Natural Language Understanding



The project investigates multilingual robotic command understanding, particularly for Bengali, English, and code-switched language.



The MuRIL model is used to understand user instructions and classify them into robotic command intents.



\### Dataset



The BengaliRoboNLP dataset was developed for evaluating Bengali-English robotic command understanding.



| Property             | Description                         |

| -------------------- | ----------------------------------- |

| Dataset name         | BengaliRoboNLP                      |

| Language             | Bengali, English, and code-switched |

| Number of utterances | 1,872                               |

| Number of speakers   | 24                                  |

| Intent categories    | 5                                   |

| Application          | Robotic command understanding       |



\### Model evaluation



The experiments compared multiple approaches, including:



\- Rule-based classification

\- TF-IDF with Logistic Regression

\- DistilBERT

\- Multilingual BERT (mBERT)

\- MuRIL



MuRIL achieved a weighted F1-score of \*\*0.9292\*\*, with a code-switched F1-score of \*\*0.9598\*\* in the reported evaluation.



\## 6. Computer Vision



The vision module uses object detection to identify objects in the robot's environment.



YOLO-based models were investigated for detecting objects relevant to robotic interaction.



\### Dataset organization



The visual dataset contains eight object classes and is divided into three subsets:



```text

vision\_dataset/

├── train/

│   ├── images/

│   └── labels/

├── valid/

│   ├── images/

│   └── labels/

└── test/

&#x20;   ├── images/

&#x20;   └── labels/

```



\### Experimental results



The computer vision experiments included YOLOv8 and YOLO11 models.



The reported YOLOv8m results improved from:



\- mAP\\@50: 0.964 to 0.976

\- mAP\\@50–95: 0.599 to 0.658



These results represent model evaluation experiments and should not be interpreted as guaranteed performance in every real-world environment.



\## 7. Repository Structure



```text

Vision-Based-Robotic-System-Thesis/

│

├── Thesis/

│   └── Thesis Book.pdf

│

├── Thesis\_project\_Code/

│   ├── esp32/

│   │   └── esp32\_robot.ino

│   ├── README.md

│   ├── asr.py

│   ├── color\_utils.py

│   ├── config.py

│   ├── depth.py

│   ├── main.py

│   ├── nlu.py

│   ├── requirements.txt

│   ├── robot\_control.py

│   └── vision.py

│

└── README.md

```



\## 8. Installation and Setup



\### Prerequisites



\- Python 3.10 or a compatible Python environment

\- Git

\- ESP32 development environment

\- Camera connected to the host computer

\- Required robotic hardware



\### Clone the repository



```bash

git clone https://github.com/Krisna-paul/Vision-Based-Robotic-System-Thesis.git



cd Vision-Based-Robotic-System-Thesis

```



\### Navigate to the project code



```bash

cd Thesis\_project\_Code

```



\### Create a virtual environment



```bash

python -m venv .venv

```



Activate it on Windows:



```powershell

.venv\\Scripts\\Activate.ps1

```



\### Install dependencies



```bash

pip install -r requirements.txt

```



\### Configure the system



Before running the application:



1\. Check the configuration settings in `config.py`.

2\. Configure the camera and model paths.

3\. Verify ESP32 serial communication settings.

4\. Connect the motor driver and servo controller.

5\. Check the power supply and common ground connections.



\### Run the application



```bash

python main.py

```



Actual hardware configuration, model availability, and connected devices are required for successful execution. Refer to the project code and configuration files for implementation-specific details.



\## 9. Dataset Availability



The associated voice and vision datasets are hosted separately on Hugging Face.



\*\*Dataset repository:\*\*



\[BengaliRoboNLP-Robotic-Vision](https://huggingface.co/datasets/Krisna34/BengaliRoboNLP-Robotic-Vision)



The repository contains:



\- Bengali-English voice recordings for robotic command research.

\- Annotated images for object detection experiments.

\- Training, validation, and testing subsets for the vision dataset.



Access and redistribution are subject to the dataset repository's availability and applicable permissions.



\## 10. Research Contributions



The main contributions of this project include:



\- Development of a Bengali-English voice- and text-controlled robotic system.

\- Investigation of multilingual and code-switched robotic command understanding using MuRIL.

\- Integration of natural language understanding with visual object detection.

\- Development of a mobile robotic platform with a 6-DOF manipulator.

\- Implementation of an embedded control architecture using ESP32.

\- Evaluation of NLP and computer vision models for human-robot interaction.



\## 11. Limitations and Future Work



The current system provides a foundation for multilingual human-robot interaction. Several areas can be explored further:



\- Improving speech recognition under noisy conditions.

\- Enhancing generalization to unseen speakers and commands.

\- Improving real-time object detection and visual perception.

\- Developing more robust object localization and manipulation.

\- Integrating more advanced robotic planning and control.

\- Extending the system toward dynamic and unstructured environments.



\## 12. Thesis Information



\*\*Title:\*\* Vision Based Voice and Text Command Control of Robotic System Using Natural Language Processing



\*\*Author:\*\* Krisna Chandra Paul



\*\*Co-author:\*\* Tanjim Samad Swapnil



\*\*Department:\*\* Mechatronics Engineering



\*\*Institution:\*\* Rajshahi University of Engineering \& Technology (RUET), Bangladesh



\*\*Year:\*\* 2026



\*\*Thesis Supervisor:\*\* Robiul Islam Sarkar



The complete undergraduate thesis is available in the `Thesis/` directory.



\## 13. Citation



If you refer to this project in academic work, please cite the associated undergraduate thesis:



```text

Krisna Chandra Paul, Tanjim Samad Swapnil.

"Vision Based Voice and Text Command Control of Robotic

System Using Natural Language Processing."

Undergraduate Thesis, Department of Mechatronics Engineering,

Rajshahi University of Engineering \& Technology (RUET), Bangladesh, 2026.

```



\## 14. Author and Contact



\*\*Krisna Chandra Paul\*\*



Mechatronics Engineering Graduate

Rajshahi University of Engineering \& Technology (RUET)



\- GitHub: \[Krisna-paul](https://github.com/Krisna-paul)

\- Hugging Face: \[Krisna34](https://huggingface.co/Krisna34)

\- LinkedIn: \[Krisna Chandra Paul](https://www.linkedin.com/in/krisna-paul-2861832b/)



\---



\*This repository documents the implementation, experiments, and research associated with the undergraduate thesis project.\*



