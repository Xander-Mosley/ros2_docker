import os
from PIL import Image
from typing import List, Tuple, Dict
import numpy as np
import torch
from torchvision.transforms import transforms as T
from torch import from_numpy
from torchvision.transforms import functional as F

from torch.utils.data import Dataset


label2id = {
    "Background clutter": (0, 0, 0),
    "Building": (128, 0, 0),
    "Road": (128, 64, 128),
    "Tree": (0, 128, 0),
    "Low vegetation": (128, 128, 0),
    "Moving car": (64, 0, 128),
    "Static car": (192, 0, 192),
    "Human": (64, 64, 0)
}

CLASS_MAPPING = {
    0: [0, 0, 0],       # Background clutter
    1: [128, 0, 0],     # Building
    2: [128, 64, 128],  # Road
    3: [0, 128, 0],     # Tree
    4: [128, 128, 0],   # Low vegetation
    5: [64, 0, 128],    # Moving car
    6: [192, 0, 192],   # Static car
    7: [64, 64, 0]      # Human
}

id2label = {}
label_names = list(label2id.keys())

for i in range(len(label_names)):
    id2label[i] = label_names[i]

label2id = {v: k for k, v in id2label.items()}
i2dcolor: Dict[int, Tuple[int, int, int]] = CLASS_MAPPING


class UAVidColorTransformer:
    def __init__(self):
        # color table.
        self.clr_tab = self.createColorTable()
        # id table.
        id_tab = {}
        for k, v in self.clr_tab.items():
            id_tab[k] = self.clr2id(v)
        self.id_tab = id_tab

    def createColorTable(self):
        clr_tab = {}
        clr_tab['Clutter'] = [0, 0, 0]
        clr_tab['Building'] = [128, 0, 0]
        clr_tab['Road'] = [128, 64, 128]
        clr_tab['Static_Car'] = [192, 0, 192]
        clr_tab['Tree'] = [0, 128, 0]
        clr_tab['Vegetation'] = [128, 128, 0]
        clr_tab['Human'] = [64, 64, 0]
        clr_tab['Moving_Car'] = [64, 0, 128]
        return clr_tab

    def colorTable(self):
        return self.clr_tab

    def clr2id(self, clr):
        return clr[0]+clr[1]*255+clr[2]*255*255

    # transform to uint8 integer label
    def transform(self, label, dtype=np.int32):
        height, width = label.shape[:2]
        # default value is index of clutter.
        newLabel = np.zeros((height, width), dtype=dtype)
        id_label = label.astype(np.int64)
        id_label = id_label[:, :, 0]+id_label[:, :, 1] * \
            255+id_label[:, :, 2]*255*255
        for tid, key in enumerate(self.clr_tab.keys()):
            val = self.id_tab[key]
            mask = (id_label == val)
            newLabel[mask] = tid
        return newLabel

    # transform back to 3 channels uint8 label
    def inverse_transform(self, label):
        label_img = np.zeros(
            shape=(label.shape[0], label.shape[1], 3), dtype=np.uint8)
        values = list(self.clr_tab.values())
        for tid, val in enumerate(values):
            mask = (label == tid)
            label_img[mask] = val
        return label_img

class SemanticSegmentationDataset(Dataset):
    """Image (semantic) segmentation dataset."""

    def __init__(self, root_dir, 
                 feature_extractor, 
                 transforms, 
                 device,
                 train=True,
                 id2color:Dict[str, Tuple[int, int, int]] = None) -> None:
        """
        Args:
            root_dir (string): Root directory of the dataset containing the images + annotations.
            feature_extractor (SegFormerFeatureExtractor): feature extractor to prepare images + segmentation maps.
            train (bool): Whether to load the training or validation set.
            id2color (Dict[str, Tuple[int, int, int]]): Mapping of class names to RGB colors.
            
        """
        self.data_dir = root_dir
        self.feature_extractor = feature_extractor
        self.transforms = transforms
        self.device = device
        self.train: bool = train
        self.mode: str = None
        if self.train:
            self.mode = "train"
        else:
            self.mode = "val"
        
        if id2color is None:
            self.id2color = CLASS_MAPPING
        else:
            self.id2color = id2color
        
        self.idcolor = UAVidColorTransformer()
        self.image_files, self.mask_files = self.get_img_ids()

        assert len(self.image_files) == len(self.mask_files), "There must be as many images as there are segmentation maps"

    def __process_image(self, image_name: str) -> torch.tensor:
        """
        Convert the image to a tensor and apply the transform
        """
        image = Image.open(image_name)
        if self.transforms is not None:
            image = self.transforms(image)
            image = F.to_tensor(image)
        # image: torch.tensor = transforms.ToTensor()(image)
        image = np.array(image)

        return image

    def __process_mask(self, mask_name: str) -> np.ndarray:
        """
        Load mask, convert to class indices, and return as a single-channel array
        """
        mask = Image.open(mask_name)
        # save the mask as an image
        if self.transforms is not None:
            mask = self.transforms(mask)
        mask = np.array(mask, dtype=np.uint8)
        # Remove extra dimensions, if any
        mask = np.squeeze(mask)
        mask = self.idcolor.transform(mask)

        # save the mask as an image
        # save_mask = Image.fromarray(mask)
        # save_mask.save('mask.png')
        return mask

    def __len__(self):
        return len(self.image_files)

    def __getitem__(self, idx):
        # image, annotation = self.load_img_and_mask(idx)
        img_name: str = self.image_files[idx]
        annotation_name: str = self.mask_files[idx]
        image = self.__process_image(img_name)
        annotation = self.__process_mask(annotation_name)
        annotation = torch.from_numpy(annotation).long()  # Convert to torch.long (int64)
        image_tensor = {}
        image_tensor['labels'] = annotation
        image_tensor['pixel_values'] = image
        
        return image_tensor


    def load_img_and_mask(self, index: int) -> Tuple[Image.Image, Image.Image]:
        img_name = self.image_files[index]
        mask_name = self.mask_files[index]
        img: Image.Image = Image.open(img_name).convert('RGB')
        mask: Image.Image = Image.open(mask_name).convert('L')
        return img, mask
    
    def get_img_ids(self) -> List[str]:
        # img_filename_list: List[str] = os.listdir(osp.join(data_root, img_dir))
        img_filename_list: List[str] = self.get_img_file_name_list()
        # mask_filename_list: List[str] = os.listdir(osp.join(data_root, mask_dir))
        mask_filename_list: List[str] = self.get_mask_file_name_list()
        assert len(img_filename_list) == len(mask_filename_list)
        return img_filename_list, mask_filename_list

    def get_img_file_name_list(self) -> List[str]:
        folders = self.__get_folders()
        img_file_names:List[str] = []

        for i, folder in enumerate(folders):
            image_folder: List[str] = self.__get_image_folders(folder)
            for image_name in image_folder:
                image_name: str
                # get the full directory path
                image_path: str = f'{self.data_dir}/{folder}/Images/{image_name}'
                img_file_names.append(image_path)

        return img_file_names

    def get_mask_file_name_list(self) -> List[str]:
        folders = self.__get_folders()
        mask_file_names:List[str] = []

        for i, folder in enumerate(folders):
            label_folder: List[str] = self.__get_label_folders(folder)
            
            for label_name in label_folder:
                label_name: str
                # get the full directory path
                label_path: str = f'{self.data_dir}/{folder}/Labels/{label_name}'
                mask_file_names.append(label_path)

        return mask_file_names

    def __get_folders(self) -> List[str]:
        folder_list = [f for f in os.listdir(
            self.data_dir) if os.path.isdir(os.path.join(self.data_dir, f))]
        return folder_list

    def __get_image_folders(self, folder: str) -> List[str]:
        images = os.listdir(f'{self.data_dir}/{folder}/Images')
        return images

    def __get_label_folders(self, folder: str) -> List[str]:
        labels = os.listdir(f'{self.data_dir}/{folder}/Labels')
        return labels    
