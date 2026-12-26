![CompostIQ — Spot possible plastic in food scraps](images/banner.png)

<p align="center">
  <a href="#windows-setup"><img alt="Python 3.12.10" src="https://img.shields.io/badge/Python-3.12.10-246799"></a>
  <a href="https://huggingface.co/fabiocigaina/TACO-yolo11s"><img alt="TACO YOLO11s" src="https://img.shields.io/badge/TACO-YOLO11s-176655"></a>
  <a href="#camera-test"><img alt="OpenCV webcam" src="https://img.shields.io/badge/OpenCV-Webcam-634aa5"></a>
  <a href="#gpu-check"><img alt="CUDA 12.8" src="https://img.shields.io/badge/CUDA-12.8-497327"></a>
</p>

<p align="center">
  <a href="#local-webcam-demo"><b>Webcam demo</b></a> · <a href="#detection-demo">Bin test</a> ·
  <a href="#system-design">Architecture</a> ·
  <a href="#windows-setup">Install</a> ·
  <a href="#run-again">Run again</a> ·
  <a href="#troubleshooting">Fix an issue</a> ·
  <a href="#team">Team</a>
</p>

## Project overview

CompostIQ helps an operator inspect food scraps before they enter a composting chamber. A webcam looks at the waste, a pretrained TACO YOLO11s model locates visible items, and OpenCV draws boxes around anything worth checking.

**The problem.** A transparent bottle can blend into wet peels. Even when the camera catches a bright cap, the detector can miss the bottle attached to it. A person still needs to inspect the load before composting.

**Current scope.** The Windows prototype runs inference locally. The sensor network, chamber controls and dashboard are proposed extensions.

## Local webcam demo

<p align="center">
  <a href="images/webcam-wrapper.png"><img src="images/webcam-wrapper.png" width="69%" alt="OpenCV preview with a blue box around the clear wrapper and a 0.30 confidence score"></a>
  <a href="images/laptop-test.png"><img src="images/laptop-test.png" width="26%" alt="Phone view of the laptop running the detector with fruit and a bag in the camera frame"></a>
</p>

**Wrapper test.** The webcam detected a clear wrapper at **0.30 confidence**, above the script’s 0.20 threshold. That triggered the red alert.

**Fruit and bag test.** The laptop preview shows a box around the bag while the fruit remains unmarked in this frame. Click either screenshot to inspect it at full size.

[Run the webcam test](#camera-test) · [Review the alert logic](#system-design)

## Detection demo

[Try the hosted model](https://huggingface.co/spaces/fabiocigaina/TACO_YOLO_Demo) · [Open the input PNG](images/input.png) · [Inspect the output PNG](images/output.png)

| Input · mixed fruit peels | Output · two detections |
|:---:|:---:|
| [![Fruit peels, a clear bottle and a blue plastic bag](images/input.png)](images/input.png) | [![Boxes around the blue bag and the bottle cap](images/output.png)](images/output.png) |

<details>
<summary><b>Play the before-and-after GIF</b></summary>

![Alternating input and annotated output](images/comparison.gif)

This loop alternates two frames from the hosted demo screenshot. The bin scene is AI-generated. The live webcam test is described [below](#camera-test).

</details>

### Hosted bin test results

![Bag and wrapper 0.48, bottle cap 0.30, bottle body missed](images/scores.svg)

The detector located the bag and cap but missed the bottle body. The scores describe individual detections. They cannot tell us the percentage of plastic in the bin or the accuracy of the system.

<details>
<summary><b>Compare with the model author's benchmark</b></summary>

| Metric | Published value |
|---|---:|
| mAP at IoU 0.50 | 31.1% |
| mAP at IoU 0.50–0.95 | 23.4% |

These [TACO model card](https://huggingface.co/fabiocigaina/TACO-yolo11s) figures cover the author's litter benchmark. Wet-waste precision and recall remain unmeasured. For a local evaluation, photograph separate loads with known items, include clean loads, and count false alarms and misses by class. Keep repeated frames of a load in the same split.

</details>

## System design

```mermaid
flowchart TD
  A[Webcam frame] --> B[OpenCV capture]
  B --> C[TACO YOLO11s on GPU or CPU]
  C --> D{Any selected class above threshold?}
  D -->|Yes| E[Draw boxes and flag possible plastic]
  D -->|No| F[Show no target detected]
  E --> G[Operator inspects the load]
  F --> G
```

<details>
<summary><b>Which classes trigger the alert?</b></summary>

| ID | TACO label | What to check |
|---:|---|---|
| 0 | Plastic bag & wrapper | Thin bags and packaging |
| 2 | Bottle | Confirm the material visually |
| 3 | Bottle cap | Look for an attached bottle |
| 5 | Other plastic | Check the item under the box |

The starting confidence threshold is 0.20. Lowering it may reveal more objects and increase false alarms. A box can include food behind an object. Buried items can escape detection entirely.

</details>

### Proposed hardware

[![CompostIQ proposed hardware, software and control logic](images/design.png)](images/design.png)

The proposed chamber uses an ESP32, temperature and moisture sensors, and load cells. The operator reviews moisture corrections and approves harvesting. The current script uses a laptop camera and sends no commands to motors or sprayers.

<!-- Add verified prototype photographs here when available. -->

## Windows setup

Use the PowerShell terminal in Antigravity or VS Code. Expand each step for commands. If the environment is already set up, [skip to the restart commands](#run-again).

<details open>
<summary><b>1 · Open the project and check Python</b></summary>

Create a folder named <code>PlasticDetection</code> on your Desktop or open the existing project using **File → Open Folder**. Choose **Terminal → New Terminal**.

```powershell
Get-Location
python --version
```

Check that the path ends in your project folder. The laptop used Python 3.12.10.

</details>

<details>
<summary><b>2 · Create and activate the virtual environment</b></summary>

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Look for `(venv)` at the prompt. Create the environment once. Activate it again in each new terminal.

</details>

<details>
<summary><b>3 · Install OpenCV, Ultralytics and Hugging Face Hub</b></summary>

```powershell
python -m pip install ultralytics opencv-python huggingface_hub
```

This also installs PyTorch. Wait for PowerShell to return. A pip upgrade notice is informational.

</details>

<a name="gpu-check"></a>
<details>
<summary><b>4 · Check whether PyTorch sees the GPU</b></summary>

```powershell
python -c "import torch; print(torch.__version__); print(torch.version.cuda); print(torch.cuda.is_available())"
```

If the last line is `True`, skip to step 8. If it is `False`, continue to step 5 for NVIDIA. CPU users can skip to step 9.

</details>

<details>
<summary><b>5 · Check the NVIDIA driver</b></summary>

```powershell
nvidia-smi
```

The reference laptop reported an RTX 4050 Laptop GPU, 6 GB VRAM, driver 581.66 and CUDA capability 13.0. The driver can run a CUDA 12.8 build. If your system differs, check the [PyTorch installer](https://pytorch.org/get-started/locally/).

</details>

<details>
<summary><b>6 · Identify a CPU-only installation</b></summary>

```powershell
python -c "import torch; print(torch.version.cuda)"
```

Our first result was `None`. The installed PyTorch build lacked CUDA support. If yours prints a CUDA version but step 4 returned `False`, check the selected Python environment and driver before changing packages.

</details>

<details>
<summary><b>7 · Install the CUDA build used on the RTX 4050</b></summary>

Run this inside the activated environment if you need the same GPU build. The torch wheel was about 2.9 GB.

```powershell
python -m pip install torch==2.10.0 torchvision==0.25.0 --index-url https://download.pytorch.org/whl/cu128
```

Wait for both packages to finish installing. The installer may remove the previous torch version first.

</details>

<details>
<summary><b>8 · Verify the GPU and installed packages</b></summary>

```powershell
python -m pip check
python -c "import torch; print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU')"
```

The actual GPU check on the development laptop returned

![True and NVIDIA GeForce RTX 4050 Laptop GPU](images/gpu.png)

</details>

<details>
<summary><b>9 · Locate or create plastic.py in the project root</b></summary>

Keep your existing script if you have one. For a fresh setup, click the project name in Explorer, then the page icon with **+**. Name the file `plastic.py`. Alternatively, run the following in the project root.

```powershell
if (!(Test-Path .\plastic.py)) { New-Item .\plastic.py -ItemType File }
```

Keep the script beside the `venv` folder. See [troubleshooting](#troubleshooting) if it ended up inside.

</details>

<details>
<summary><b>10 · Review the webcam script or copy it for a fresh setup</b></summary>

This version uses the same pretrained weights and detection settings. It adds Escape, uppercase Q and window-close handling, and releases the webcam when interrupted. Paste into an empty `plastic.py` and press **Ctrl + S**. Review the [model source](https://huggingface.co/fabiocigaina/TACO-yolo11s/tree/main) before loading downloaded weights.

```python
import cv2
import torch
from huggingface_hub import hf_hub_download
from ultralytics import YOLO

weights = hf_hub_download(
    repo_id="fabiocigaina/TACO-yolo11s",
    filename="best_model.pt",
)
model = YOLO(weights)
device = 0 if torch.cuda.is_available() else "cpu"
print("Device:", device, "Classes:", model.names)

window = "Plastic Detection"
cap = cv2.VideoCapture(0)
try:
    if not cap.isOpened():
        raise RuntimeError("Camera not detected")
    while True:
        ok, frame = cap.read()
        if not ok:
            print("Could not read a frame")
            break
        result = model.predict(
            frame, conf=0.20, imgsz=896, device=device,
            classes=[0, 2, 3, 5], verbose=False
        )[0]
        view = result.plot()
        found = len(result.boxes) > 0
        status = "POSSIBLE PLASTIC DETECTED" if found else "NO TARGET DETECTED"
        color = (0, 0, 255) if found else (0, 255, 0)
        cv2.putText(view, status, (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
                    0.8, color, 2)
        cv2.imshow(window, view)
        if cv2.waitKey(1) & 0xFF in (ord("q"), ord("Q"), 27):
            break
        if cv2.getWindowProperty(window, cv2.WND_PROP_VISIBLE) < 1:
            break
except KeyboardInterrupt:
    print("Stopped")
finally:
    cap.release()
    cv2.destroyAllWindows()
```

</details>

<a name="camera-test"></a>
<details open>
<summary><b>11 · Run a live webcam test</b></summary>

```powershell
python plastic.py
```

Allow camera access. The first run downloads the model weights. Keep the webcam position fixed and try three scenes.

| Scene | What to record |
|---|---|
| Fruit peels alone | Any false alarms |
| Add a bag and a clear bottle | Whether the bag, bottle and cap have separate boxes |
| Partly cover the bottle | Whether the body disappears before the cap |

Click the webcam window and press **q** to quit. If it stops responding, focus PowerShell and press **Ctrl + C**.

</details>

## Run again

Open a new PowerShell terminal in the project folder. This command uses the virtual environment directly.

```powershell
.\venv\Scripts\python.exe .\plastic.py
```

## Troubleshooting

<details>
<summary>File is inside venv or Python cannot find plastic.py</summary>

From the project root, move the script only if there is no existing root copy.

```powershell
if ((Test-Path .\venv\plastic.py) -and !(Test-Path .\plastic.py)) {
    Move-Item .\venv\plastic.py .\plastic.py
}
Get-ChildItem .\plastic.py
```

</details>

<details>
<summary>Camera is busy, the window freezes or q does nothing</summary>

Close other camera apps and allow desktop camera access in Windows Settings. For a second camera, try `cv2.VideoCapture(1)`. The original script listens for lowercase **q** while the preview has focus. Use **Ctrl + C** in the terminal to interrupt it. If Python remains stuck, terminate only the terminal running the detector.

</details>

<details>
<summary>Terminal appears idle or CUDA returns False</summary>

The first PyTorch import can take a while. Wait for the prompt, then check the active interpreter.

```powershell
python -c "import sys; print(sys.executable)"
```

The path should end in `venv\Scripts\python.exe`. Return to the [GPU check](#gpu-check) or use [Run again](#run-again) to select the project environment directly.

</details>

## Team

**Karan Mishra** · Local detector setup and testing

Model credit goes to [Fabio Cigaina](https://huggingface.co/fabiocigaina/TACO-yolo11s) for the pretrained detector built on [TACO](https://github.com/pedropro/TACO). The input and output panels come from the [hosted demo](https://huggingface.co/spaces/fabiocigaina/TACO_YOLO_Demo).

[Back to overview](#project-overview) · [Run the detector](#camera-test)
