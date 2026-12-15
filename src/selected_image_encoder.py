
import json
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from pathlib import Path
from PIL import Image, ImageOps
from torchvision import models, transforms
from torchvision.transforms import InterpolationMode
from urllib.parse import urlparse


class TrendPilotImageEncoder:

    def __init__(self, config_path, device=None):

        with open(config_path) as file:
            self.config = json.load(file)

        self.model_name = self.config["model_name"]

        self.device = torch.device(
            device or (
                "cpu"
            )
        )

        weight_name = self.config[
            "pretrained_weights"
        ]

        if self.model_name == "ResNet50":

            weights = models.ResNet50_Weights[
                weight_name
            ]

            self.model = models.resnet50(
                weights=None
            )

            preprocessing_key = "resnet50"

        elif self.model_name == "EfficientNet-B0":

            weights = models.EfficientNet_B0_Weights[
                weight_name
            ]

            self.model = models.efficientnet_b0(
                weights=None
            )

            preprocessing_key = "efficientnet_b0"

        else:

            raise ValueError(
                f"Unsupported model: {self.model_name}"
            )

        # Read the exact original torchvision checkpoint locally. Passing a
        # weights enum to the constructor could silently fetch missing weights.
        checkpoint = Path(config_path).parent / "encoder_weights" / "torch" / "checkpoints" / Path(urlparse(weights.url).path).name
        if not checkpoint.is_file():
            raise FileNotFoundError(f"Local image encoder checkpoint is missing: {checkpoint.name}")
        self.model.load_state_dict(torch.load(checkpoint, map_location="cpu", weights_only=True))
        if self.model_name == "ResNet50":
            self.model.fc = nn.Identity()
        else:
            self.model.classifier = nn.Identity()

        self.model = self.model.to(
            self.device
        ).eval()

        for parameter in self.model.parameters():
            parameter.requires_grad = False

        original_config = self.config[
            "original_preprocessing_config"
        ]

        preprocessing = original_config[
            preprocessing_key
        ]

        self.exif_correction = original_config.get(
            "exif_orientation_correction",
            True
        )

        self.embedding_dimension = self.config[
            "feature_extraction"
        ]["embedding_dimension"]

        self.transform = transforms.Compose([

            transforms.Resize(

                tuple(self.config["input_size"]),

                interpolation=InterpolationMode[
                    preprocessing["interpolation"].upper()
                ],

                antialias=original_config.get(
                    "antialias", True
                )
            ),

            transforms.ToTensor(),

            transforms.Normalize(

                mean=preprocessing["mean"],

                std=preprocessing["std"]

            )

        ])


    def encode(self, image_input):

        if isinstance(
            image_input,
            (str, Path)
        ):

            with Image.open(image_input) as img:

                if self.exif_correction:
                    img = ImageOps.exif_transpose(img)

                image = img.convert("RGB")

        elif isinstance(image_input, Image.Image):

            image = image_input.copy()

            if self.exif_correction:
                image = ImageOps.exif_transpose(image)

            image = image.convert("RGB")

        else:

            raise TypeError(
                "Expected an image path or PIL image."
            )

        tensor = self.transform(image)

        tensor = tensor.unsqueeze(0).to(
            self.device
        )

        with torch.inference_mode():

            embedding = self.model(tensor)

            embedding = F.normalize(
                embedding,
                p=2,
                dim=1
            )

        embedding = (
            embedding.cpu()
            .numpy()
            .flatten()
        )

        if (embedding.shape != (self.embedding_dimension,)
            or not np.isfinite(embedding).all()
            or not np.isclose(np.linalg.norm(embedding), 1.0, atol=1e-5)):
            raise ValueError("Invalid image encoder output.")

        return embedding


# Preserve one canonical module for legacy bare imports.
if __name__ == "selected_image_encoder":
    import importlib
    import sys
    sys.modules[__name__] = importlib.import_module("src.selected_image_encoder")
