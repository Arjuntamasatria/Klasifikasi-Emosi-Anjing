"""Arsitektur Custom ResNet-50 milik tim model.

Disusun ulang dari nama dan ukuran tensor di checkpoint
`custom_resnet50_RGB_b4e30lr0,0001.pth` (key `model_state`):

    conv1 7x7/2 -> bn1 -> relu -> maxpool 3x3/2
    -> layer1..layer4 (Bottleneck, [3, 4, 6, 3] blok, ekspansi 4)
    -> avgpool (1x1) -> fc (2048 -> jumlah kelas)

Tiap Bottleneck: conv1 1x1 -> conv2 3x3 -> conv3 1x1, masing-masing diikuti BN,
plus `shortcut` (Conv 1x1 + BN pada blok pertama tiap layer, identitas pada blok lain).
Stride downsampling diletakkan di conv2 (3x3), seperti ResNet v1.5 / torchvision.
Bisa dipindah ke conv1 lewat `stride_on` di config.json bila notebook training berbeda.
"""
from __future__ import annotations

import torch
import torch.nn as nn


class Bottleneck(nn.Module):
    expansion = 4

    def __init__(self, in_planes: int, planes: int, stride: int = 1, stride_on: str = "conv2"):
        super().__init__()
        s1, s2 = (stride, 1) if stride_on == "conv1" else (1, stride)
        out = planes * self.expansion
        self.conv1 = nn.Conv2d(in_planes, planes, kernel_size=1, stride=s1, bias=False)
        self.bn1 = nn.BatchNorm2d(planes)
        self.conv2 = nn.Conv2d(planes, planes, kernel_size=3, stride=s2, padding=1, bias=False)
        self.bn2 = nn.BatchNorm2d(planes)
        self.conv3 = nn.Conv2d(planes, out, kernel_size=1, bias=False)
        self.bn3 = nn.BatchNorm2d(out)
        self.relu = nn.ReLU(inplace=True)

        self.shortcut = nn.Sequential()
        if stride != 1 or in_planes != out:
            self.shortcut = nn.Sequential(
                nn.Conv2d(in_planes, out, kernel_size=1, stride=stride, bias=False),
                nn.BatchNorm2d(out),
            )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        y = self.relu(self.bn1(self.conv1(x)))
        y = self.relu(self.bn2(self.conv2(y)))
        y = self.bn3(self.conv3(y))
        return self.relu(y + self.shortcut(x))


class CustomResNet50(nn.Module):
    def __init__(self, num_classes: int = 4, in_channels: int = 3, stride_on: str = "conv2"):
        super().__init__()
        self.stride_on = stride_on
        self.in_planes = 64
        self.conv1 = nn.Conv2d(in_channels, 64, kernel_size=7, stride=2, padding=3, bias=False)
        self.bn1 = nn.BatchNorm2d(64)
        self.relu = nn.ReLU(inplace=True)
        self.maxpool = nn.MaxPool2d(kernel_size=3, stride=2, padding=1)
        self.layer1 = self._make_layer(64, 3, stride=1)
        self.layer2 = self._make_layer(128, 4, stride=2)
        self.layer3 = self._make_layer(256, 6, stride=2)
        self.layer4 = self._make_layer(512, 3, stride=2)
        self.avgpool = nn.AdaptiveAvgPool2d((1, 1))
        self.fc = nn.Linear(512 * Bottleneck.expansion, num_classes)

    def _make_layer(self, planes: int, blocks: int, stride: int) -> nn.Sequential:
        layers = []
        for s in [stride] + [1] * (blocks - 1):
            layers.append(Bottleneck(self.in_planes, planes, s, self.stride_on))
            self.in_planes = planes * Bottleneck.expansion
        return nn.Sequential(*layers)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.maxpool(self.relu(self.bn1(self.conv1(x))))
        x = self.layer4(self.layer3(self.layer2(self.layer1(x))))
        x = torch.flatten(self.avgpool(x), 1)
        return self.fc(x)  # logits; softmax dilakukan di inference.py
