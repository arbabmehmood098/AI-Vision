# 👥 Crowd Counting Module – Smart Eye (Safe City Project)

This module is adapted from the excellent [CSRNet-pytorch](https://github.com/leeyeehoo/CSRNet-pytorch) repository by leeyeehoo. We gratefully acknowledge their work and recommend citing their paper if you use this module in your research:

> Li, Y., Zhang, X., & Chen, D. (2018). CSRNet: Dilated Convolutional Neural Networks for Understanding the Highly Congested Scenes. *CVPR 2018*. [Paper Link](https://arxiv.org/abs/1802.10062)

## 📦 About CSRNet

CSRNet is a deep learning model for crowd counting, especially effective in highly congested scenes. The original code and pre-trained models are available at [leeyeehoo/CSRNet-pytorch](https://github.com/leeyeehoo/CSRNet-pytorch).

## 🚦 Integration in Smart Eye

As part of the **Smart Eye** project, this module is used for real-time crowd monitoring in smart city environments. We leverage CSRNet to estimate crowd density and count people in surveillance video streams, enabling:

- Live crowd analytics for public safety
- Automated alerts for overcrowding
- Data-driven urban management

## 🛠️ Usage

1. **Install dependencies**  
   See [`requirements.txt`](requirements.txt) for required packages.

2. **Run the crowd counter**  
   ```bash
   python3 crowd-counter.py
   ```

3. **Model**  
   The pre-trained model [`partBmodel_best.pth.tar`](partBmodel_best.pth.tar) is included for immediate use.

## 🎥 Configuring the Input Video

By default, the module uses your webcam as the input source. To use a video file instead, open `crowd-counter.py` and locate the following line:

```python
cap = cv2.VideoCapture(0)
```

Replace `0` with the path to your video file. For example:

```python
cap = cv2.VideoCapture("your_video.mp4")
```

- Use `0` for the default webcam.
- Use a file path (e.g., `"videos/crowd_scene.mp4"`) to process a saved video.

Make sure the video file exists at the specified location before running the script.

## 📖 Citation

If you use this module, please cite the original authors:

```
@inproceedings{li2018csrnet,
  title={CSRNet: Dilated Convolutional Neural Networks for Understanding the Highly Congested Scenes},
  author={Li, Yuhong and Zhang, Xiaofan and Chen, Deming},
  booktitle={Proceedings of the IEEE conference on computer vision and pattern recognition},
  pages={1091--1100},
  year={2018}
}
```

## 🙏 Acknowledgements

- [leeyeehoo/CSRNet-pytorch](https://github.com/leeyeehoo/CSRNet-pytorch) for the original implementation.
- The Smart Eye team for integration and real-time enhancements