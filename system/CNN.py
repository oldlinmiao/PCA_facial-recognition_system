"""
卷积神经网络（与教材 nndl/exercise chap5_CNN 中 PyTorch 版结构一致）。

参考: https://github.com/nndl/exercise/tree/master/chap5_CNN
- 习题要求：补全 Conv2d 参数与 flatten 的 view；两层卷积 + 池化 + 全连接，
  MNIST 上精度目标 >96%。
- 本模块将「填空」后的结构抽成 `NndlStyleCNN`，并支持正方形灰度输入边长 `input_hw`
  （28 对应 MNIST；64 对应本项目中 ORL 预处理尺寸）。

说明：原 notebook 在 forward 末尾对输出做了 softmax，再与 CrossEntropyLoss 联用，
二者语义重复。此处 forward 只返回 logits，与 `nn.CrossEntropyLoss` 标准用法一致。

与 PCA/特征脸的关系（本课题叙事）：
- PCA：把高维像素映到低维子空间，在投影空间里用距离做识别，避免在原始像素维上逐点比对。
- CNN：卷积+fc 得到固定维深度特征；识别在特征空间做最近邻，与 PCA+欧氏最近邻同一思路。
- 像素只做 resize 与尺度归一化；判别在特征层。大规模库可对每人存一条特征原型（如类均值）再比对。
"""
from __future__ import annotations

from typing import Callable, Dict, List, Tuple

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, Dataset
from debug_log import debug_log

# ---------------------------------------------------------------------------
# 与 CNN_pytorch.ipynb 一致的网络（参数已按习题注释补全）
# ---------------------------------------------------------------------------


class NndlStyleCNN(nn.Module):
    """
    双卷积块 + 全连接，输入单通道灰度图 (N, 1, H, H)，`H == input_hw` 且需被 4 整除。

    与 notebook 对应关系：
    - conv1: patch 7×7，1→32 通道，stride=1，padding=same（边长不变），ReLU，MaxPool2d(2)
    - conv2: patch 5×5，32→64 通道，padding=same，stride=1，ReLU，MaxPool2d(2)
    - 经两次 2×2 池化后空间边长为 input_hw // 4（MNIST 时为 7）
    - fc1: (input_hw//4)²×64 → 1024；Dropout；fc2: 1024 → num_classes
    """

    def __init__(
        self,
        num_classes: int,
        *,
        input_hw: int = 28,
        dropout_p: float = 0.3,
    ) -> None:
        super().__init__()
        if input_hw <= 0 or input_hw % 4 != 0:
            raise ValueError("input_hw 必须为正且能被 4 整除（两次 MaxPool2d(2)）。")

        # line 1: 1 in channels, 32 out, kernel 7, stride 1, padding 使输入输出同尺寸
        self.conv1 = nn.Sequential(
            nn.Conv2d(
                in_channels=1,
                out_channels=32,
                kernel_size=7,
                stride=1,
                padding=3,
            ),
            nn.ReLU(),
            nn.MaxPool2d(2),
        )
        # line 1: 32→64, kernel 5, padding=same, stride 1; line 2 ReLU; line 3 MaxPool2d(2)
        self.conv2 = nn.Sequential(
            nn.Conv2d(
                in_channels=32,
                out_channels=64,
                kernel_size=5,
                stride=1,
                padding=2,
            ),
            nn.ReLU(),
            nn.MaxPool2d(2),
        )
        h = input_hw // 4
        flat_dim = h * h * 64
        self.fc1 = nn.Linear(flat_dim, 1024, bias=True)
        self.dropout = nn.Dropout(dropout_p)
        self.fc2 = nn.Linear(1024, num_classes, bias=True)
        self.embedding_dim = 1024

    def forward_embeddings(self, x: torch.Tensor) -> torch.Tensor:
        """卷积 + fc1+ReLU 得到的特征向量，用于与 PCA 投影系数类似的「特征空间」匹配。"""
        x = self.conv1(x)
        x = self.conv2(x)
        x = x.view(x.size(0), -1)
        return F.relu(self.fc1(x))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = self.forward_embeddings(x)
        h = self.dropout(h)
        return self.fc2(h)


# ---------------------------------------------------------------------------
# ORL：标签映射与 Dataset
# ---------------------------------------------------------------------------


def build_subject_label_maps_from_labels(y_train: List[str]) -> Tuple[Dict[str, int], Dict[int, str]]:
    """按标签字符串排序后编号，适用于任意数据集。"""
    subjects = sorted(set(y_train))
    stoi = {s: i for i, s in enumerate(subjects)}
    itos = {i: s for s, i in stoi.items()}
    return stoi, itos


class OrlTensorDataset(Dataset):
    """灰度图 float32 [0,1]，形状 (1, H, H)。"""

    def __init__(
        self,
        images: List[np.ndarray],
        labels: List[int],
        *,
        size: Tuple[int, int] = (64, 64),
    ) -> None:
        self._images = images
        self._labels = labels
        self._size = size

    def __len__(self) -> int:
        return len(self._labels)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, torch.Tensor]:
        import cv2

        img = self._images[idx]
        if img.shape[0] != self._size[0] or img.shape[1] != self._size[1]:
            img = cv2.resize(img, self._size, interpolation=cv2.INTER_AREA)
        x = img.astype(np.float32) / 255.0
        t = torch.from_numpy(x).unsqueeze(0)
        y = torch.tensor(self._labels[idx], dtype=torch.long)
        return t, y


def orl_images_to_class_ids(
    y_str: List[str], stoi: Dict[str, int]
) -> List[int]:
    return [stoi[s] for s in y_str]


# ---------------------------------------------------------------------------
# 训练 / 预测（ORL）
# ---------------------------------------------------------------------------


def train_orl_cnn(
    *,
    dataset: str = "ORL",
    input_hw: int = 64,
    epochs: int = 5,
    batch_size: int = 32,
    lr: float = 1e-4,
    device: str | None = None,
    x_train_override: List[np.ndarray] | None = None,
    y_train_override: List[str] | None = None,
    progress_callback: Callable[[float, str], None] | None = None,
) -> Tuple[NndlStyleCNN, Dict[str, int], Dict[int, str]]:
    """
    在固定划分训练集上训练 CNN（测试集不参与训练）；`dataset` 与 `unified_face_data` 一致。
    划分规则与 `build_fixed_split` 一致（按全库规模决定每人最后 3 或 5 张为测试）。
    需已安装 torch；CPU/GPU 均可。
    """
    from test_datasets.unified_face_data import build_fixed_split

    dev = device or ("cuda" if torch.cuda.is_available() else "cpu")
    if x_train_override is not None and y_train_override is not None:
        x_train = x_train_override
        y_train_s = y_train_override
    else:
        x_train, y_train_s, _, _ = build_fixed_split(dataset)
    stoi, itos = build_subject_label_maps_from_labels(y_train_s)
    num_classes = len(stoi)
    y_train = orl_images_to_class_ids(y_train_s, stoi)

    ds = OrlTensorDataset(x_train, y_train, size=(input_hw, input_hw))
    loader = DataLoader(ds, batch_size=batch_size, shuffle=True, drop_last=False)

    model = NndlStyleCNN(num_classes=num_classes, input_hw=input_hw).to(dev)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    loss_fn = nn.CrossEntropyLoss()

    if progress_callback is not None:
        progress_callback(0.0, f"CNN 训练准备完成：0/{max(int(epochs), 1)} epoch")

    model.train()
    for epoch in range(epochs):
        epoch_loss = 0.0
        seen = 0
        correct = 0
        for xb, yb in loader:
            xb = xb.to(dev)
            yb = yb.to(dev)
            opt.zero_grad()
            logits = model(xb)
            loss = loss_fn(logits, yb)
            loss.backward()
            opt.step()
            bsz = int(yb.shape[0])
            epoch_loss += float(loss.item()) * bsz
            seen += bsz
            pred = torch.argmax(logits, dim=1)
            correct += int((pred == yb).sum().item())

        if seen > 0 and (
            epoch == 0 or epoch == max(epochs // 2, 0) or epoch == epochs - 1
        ):
            # #region agent log
            debug_log(
                run_id="run-frontend",
                hypothesis_id="H18",
                location="CNN.py:train_orl_cnn",
                message="cnn epoch checkpoint",
                data={
                    "dataset": dataset,
                    "epoch": int(epoch + 1),
                    "epochs": int(epochs),
                    "train_loss": float(epoch_loss / seen),
                    "train_acc": float(correct / seen),
                    "train_seen": int(seen),
                },
            )
            # #endregion
        if progress_callback is not None:
            done = int(epoch + 1)
            total = max(int(epochs), 1)
            progress_callback(done / total, f"CNN 训练中：{done}/{total} epoch")

    model.eval()
    return model, stoi, itos


def _gray_to_model_input(
    gray_image: np.ndarray, *, input_hw: int, device: torch.device
) -> torch.Tensor:
    """与 `OrlTensorDataset` / 推理接口一致：resize 至 input_hw，归一化到 [0,1]。"""
    import cv2

    g = gray_image
    if g.shape[0] != input_hw or g.shape[1] != input_hw:
        g = cv2.resize(g, (input_hw, input_hw), interpolation=cv2.INTER_AREA)
    t = torch.from_numpy(g.astype(np.float32) / 255.0).view(1, 1, input_hw, input_hw).to(device)
    return t


@torch.no_grad()
def orl_cnn_query_embedding(
    model: NndlStyleCNN,
    gray_image: np.ndarray,
    *,
    input_hw: int = 64,
    device: str | None = None,
) -> np.ndarray:
    """单张图 -> (embedding_dim,) float32，用于特征空间距离。"""
    dev_t = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
    model.eval()
    x = _gray_to_model_input(gray_image, input_hw=input_hw, device=dev_t)
    h = model.forward_embeddings(x)
    return h.cpu().numpy().reshape(-1)


@torch.no_grad()
def compute_train_embeddings(
    model: NndlStyleCNN,
    images: List[np.ndarray],
    *,
    input_hw: int = 64,
    batch_size: int = 64,
    device: str | None = None,
) -> np.ndarray:
    """训练集每张图一条特征，形状 (n, embedding_dim)。"""
    dev_t = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
    model.eval()
    chunks: list[np.ndarray] = []
    for i in range(0, len(images), batch_size):
        batch_imgs = images[i : i + batch_size]
        xs = [_gray_to_model_input(im, input_hw=input_hw, device=dev_t) for im in batch_imgs]
        xb = torch.cat(xs, dim=0)
        h = model.forward_embeddings(xb)
        chunks.append(h.cpu().numpy())
    return np.vstack(chunks)


def predict_orl_embedding_nn_label(
    model: NndlStyleCNN,
    gray_image: np.ndarray,
    train_embeddings: np.ndarray,
    train_labels: List[str],
    *,
    input_hw: int = 64,
    device: str | None = None,
) -> str:
    """与 PCA+最近邻一致：查询特征与训练集特征行比欧氏距离，取最近样本的标签。"""
    q = orl_cnn_query_embedding(model, gray_image, input_hw=input_hw, device=device)
    dists = np.linalg.norm(train_embeddings - q, axis=1)
    return train_labels[int(np.argmin(dists))]


@torch.no_grad()
def predict_orl_class_softmax(
    model: NndlStyleCNN,
    gray_image: np.ndarray,
    *,
    input_hw: int = 64,
    device: str | None = None,
) -> int:
    """单张灰度图 -> 类别 id（全连接 softmax 路径，仅调试/对比用）。"""
    dev_t = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
    model.eval()
    x = _gray_to_model_input(gray_image, input_hw=input_hw, device=dev_t)
    logits = model(x)
    return int(torch.argmax(logits, dim=1).item())


# ---------------------------------------------------------------------------
# MNIST 演示（与习题 README 一致：精度目标 >96%，需 torchvision）
# ---------------------------------------------------------------------------


def train_mnist_demo(
    *,
    max_epoch: int = 3,
    batch_size: int = 50,
    lr: float = 1e-4,
    device: str | None = None,
) -> NndlStyleCNN:
    """下载/使用 MNIST，训练 `NndlStyleCNN`（input_hw=28, num_classes=10）。"""
    import torchvision

    dev = device or ("cuda" if torch.cuda.is_available() else "cpu")
    train_data = torchvision.datasets.MNIST(
        root="./mnist/",
        train=True,
        transform=torchvision.transforms.ToTensor(),
        download=True,
    )
    loader = DataLoader(train_data, batch_size=batch_size, shuffle=True)

    model = NndlStyleCNN(num_classes=10, input_hw=28).to(dev)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    loss_fn = nn.CrossEntropyLoss()

    model.train()
    for _ in range(max_epoch):
        for xb, yb in loader:
            xb, yb = xb.to(dev), yb.to(dev)
            opt.zero_grad()
            logits = model(xb)
            loss = loss_fn(logits, yb)
            loss.backward()
            opt.step()

    model.eval()
    return model


@torch.no_grad()
def mnist_test_accuracy(
    model: NndlStyleCNN,
    *,
    n_samples: int = 500,
    device: str | None = None,
) -> float:
    """与 notebook 中 test() 类似：取前 n 条测试集算准确率。"""
    import torchvision

    dev = device or ("cuda" if torch.cuda.is_available() else "cpu")
    test_data = torchvision.datasets.MNIST(root="./mnist/", train=False, download=True)
    # 新版 torchvision 使用 data/targets；旧版为 test_data/test_labels
    images = getattr(test_data, "data", None)
    labels = getattr(test_data, "targets", None)
    if images is None:
        images = test_data.test_data
    if labels is None:
        labels = test_data.test_labels
    x = images[:n_samples].unsqueeze(1).to(dev).float() / 255.0
    y = np.array(labels[:n_samples])
    model.eval()
    pred = model(x).argmax(dim=1).cpu().numpy()
    return float(np.mean(pred == y))


if __name__ == "__main__":
    # 快速验证结构与 MNIST 流程（首次运行会下载数据）
    print("Training NndlStyleCNN on MNIST (demo)...")
    m = train_mnist_demo(max_epoch=2)
    acc = mnist_test_accuracy(m, n_samples=500)
    print(f"MNIST test accuracy (500 samples): {acc * 100:.2f}%")
