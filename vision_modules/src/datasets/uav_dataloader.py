import glob
import os
import torch
import numpy as np
from tqdm import tqdm
from torch.utils.data import DataLoader
from torch.utils.data import Dataset
from torchvision.transforms import functional as F
from torchvision import datasets, utils, transforms
from typing import List, Optional, Tuple, Any, Dict, Union
from transformers import SegformerImageProcessor

from PIL import Image

"""
Dataset class for the UAV Dataset
https://uavid.nl/
https://github.com/YeLyuUT/UAVidToolKit
https://www.kaggle.com/code/vikram12301/multiclass-semantic-segmentation-pytorch
"""

LABEL_TO_COLOR = {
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

# get length of class
num_classes = len(CLASS_MAPPING)

from torch.utils.data import Dataset
import albumentations as albu
import numpy as np
import torch
from PIL import Image
import os
import os.path as osp
import random


ORIGIN_IMG_SIZE = (1024, 1024)

class UAVID(Dataset):
    def __init__(
        self,
        data_root: str = 'data/uavid/val',
        mode: str = 'val',
        img_dir: str = 'images',
        mask_dir: str = 'masks',
        img_suffix: str = '.png',
        mask_suffix: str = '.png',
        transform: Optional[Any] = None,
        mosaic_ratio: float = 0.0,
        img_size: Tuple[int, int] = ORIGIN_IMG_SIZE,
    ) -> None:
        self.data_dir: str = data_root
        self.img_dir: str = img_dir
        self.mask_dir: str = mask_dir
        self.img_suffix: str = img_suffix
        self.mask_suffix: str = mask_suffix
        self.transform: Optional[Any] = transform
        self.mode: str = mode
        self.mosaic_ratio: float = mosaic_ratio
        self.img_size: Tuple[int, int] = img_size
        self.img_files, self.mask_files, self.img_ids = self.get_img_ids(
            self.data_dir, self.img_dir, self.mask_dir
        )
        # self.img_ids: List[str] = self.get_img_ids(self.data_dir, self.img_dir, self.mask_dir)

    def __getitem__(self, index: int) -> Dict[str, Union[torch.Tensor, str]]:
        p_ratio: float = random.random()
        if p_ratio > self.mosaic_ratio or self.mode in ['val', 'test']:
            img, mask = self.load_img_and_mask(index)
            # save the image
            if self.transform:
                img_array: np.ndarray = np.array(img)
                mask_array: np.ndarray = np.array(mask)
                # save the images
                transformed: Dict[str, Any] = self.transform(image=img_array.copy(), mask=mask_array.copy())
                img_array = transformed["image"]
                mask_array = transformed["mask"]
                # convert back to PIL image
                mask_image = Image.fromarray(mask_array)
            else:
                img_array = np.array(img)
                mask_array = np.array(mask)
        else:
            img, mask = self.load_mosaic_img_and_mask(index)
            if self.transform:
                img_array = np.array(img)
                mask_array = np.array(mask)
                transformed = self.transform(image=img_array.copy(), mask=mask_array.copy())
                img_array = transformed["image"]
                mask_array = transformed["mask"]
            else:
                img_array = np.array(img)
                mask_array = np.array(mask)
        

        img_tensor: torch.Tensor = torch.from_numpy(img_array).permute(2, 0, 1).float()
        mask_tensor: torch.Tensor = torch.from_numpy(mask_array).long()
        img_id: str = self.img_ids[index]
        results: Dict[str, Union[torch.Tensor, str]] = {
            'img': img_tensor,
            'gt_semantic_seg': mask_tensor,
            'img_id': img_id
        }
        return results

    def __len__(self) -> int:
        return len(self.img_ids)

    def get_img_ids(self, data_root: str, img_dir: str, mask_dir: str) -> List[str]:
        # img_filename_list: List[str] = os.listdir(osp.join(data_root, img_dir))
        img_filename_list: List[str] = self.get_img_file_name_list()
        # mask_filename_list: List[str] = os.listdir(osp.join(data_root, mask_dir))
        mask_filename_list: List[str] = self.get_mask_file_name_list()
        assert len(img_filename_list) == len(mask_filename_list)
        img_ids: List[str] = [filename.split('.')[0] for filename in mask_filename_list]
        return img_filename_list, mask_filename_list, img_ids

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
        print("len(folders)", len(folders))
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

    def load_img_and_mask(self, index: int) -> Tuple[Image.Image, Image.Image]:
        img_id: str = self.img_ids[index]
        #img_name: str = osp.join(self.data_dir, self.img_dir, img_id + self.img_suffix)
        #mask_name: str = osp.join(self.data_dir, self.mask_dir, img_id + self.mask_suffix)
        img_name = self.img_files[index]
        mask_name = self.mask_files[index]
        img: Image.Image = Image.open(img_name).convert('RGB')
        mask: Image.Image = Image.open(mask_name).convert('L')
        return img, mask

    def load_mosaic_img_and_mask(self, index: int) -> Tuple[Image.Image, Image.Image]:
        indexes: List[int] = [index] + [random.randint(0, len(self.img_ids) - 1) for _ in range(3)]
        img_a, mask_a = self.load_img_and_mask(indexes[0])
        img_b, mask_b = self.load_img_and_mask(indexes[1])
        img_c, mask_c = self.load_img_and_mask(indexes[2])
        img_d, mask_d = self.load_img_and_mask(indexes[3])

        img_a_arr: np.ndarray = np.array(img_a)
        mask_a_arr: np.ndarray = np.array(mask_a)
        img_b_arr: np.ndarray = np.array(img_b)
        mask_b_arr: np.ndarray = np.array(mask_b)
        img_c_arr: np.ndarray = np.array(img_c)
        mask_c_arr: np.ndarray = np.array(mask_c)
        img_d_arr: np.ndarray = np.array(img_d)
        mask_d_arr: np.ndarray = np.array(mask_d)

        h: int = self.img_size[0]
        w: int = self.img_size[1]

        start_x: int = w // 4
        start_y: int = h // 4
        # The coordinates of the splice center
        offset_x: int = random.randint(start_x, w - start_x)
        offset_y: int = random.randint(start_y, h - start_y)

        crop_size_a: Tuple[int, int] = (offset_x, offset_y)
        crop_size_b: Tuple[int, int] = (w - offset_x, offset_y)
        crop_size_c: Tuple[int, int] = (offset_x, h - offset_y)
        crop_size_d: Tuple[int, int] = (w - offset_x, h - offset_y)

        random_crop_a = albu.RandomCrop(width=crop_size_a[0], height=crop_size_a[1])
        random_crop_b = albu.RandomCrop(width=crop_size_b[0], height=crop_size_b[1])
        random_crop_c = albu.RandomCrop(width=crop_size_c[0], height=crop_size_c[1])
        random_crop_d = albu.RandomCrop(width=crop_size_d[0], height=crop_size_d[1])

        croped_a: Dict[str, np.ndarray] = random_crop_a(image=img_a_arr.copy(), mask=mask_a_arr.copy())
        croped_b: Dict[str, np.ndarray] = random_crop_b(image=img_b_arr.copy(), mask=mask_b_arr.copy())
        croped_c: Dict[str, np.ndarray] = random_crop_c(image=img_c_arr.copy(), mask=mask_c_arr.copy())
        croped_d: Dict[str, np.ndarray] = random_crop_d(image=img_d_arr.copy(), mask=mask_d_arr.copy())

        img_crop_a: np.ndarray = croped_a['image']
        mask_crop_a: np.ndarray = croped_a['mask']
        img_crop_b: np.ndarray = croped_b['image']
        mask_crop_b: np.ndarray = croped_b['mask']
        img_crop_c: np.ndarray = croped_c['image']
        mask_crop_c: np.ndarray = croped_c['mask']
        img_crop_d: np.ndarray = croped_d['image']
        mask_crop_d: np.ndarray = croped_d['mask']

        top: np.ndarray = np.concatenate((img_crop_a, img_crop_b), axis=1)
        bottom: np.ndarray = np.concatenate((img_crop_c, img_crop_d), axis=1)
        img_combined: np.ndarray = np.concatenate((top, bottom), axis=0)

        top_mask: np.ndarray = np.concatenate((mask_crop_a, mask_crop_b), axis=1)
        bottom_mask: np.ndarray = np.concatenate((mask_crop_c, mask_crop_d), axis=1)
        mask_combined: np.ndarray = np.concatenate((top_mask, bottom_mask), axis=0)

        mask_combined = np.ascontiguousarray(mask_combined)
        img_combined = np.ascontiguousarray(img_combined)
        img_final: Image.Image = Image.fromarray(img_combined)
        mask_final: Image.Image = Image.fromarray(mask_combined)
        return img_final, mask_final


def mask2rgb(mask: np.ndarray) -> np.ndarray:
    """
    Convert a single-channel mask to an RGB image
    """
    rgb = np.zeros((mask.shape[0], mask.shape[1], 3), dtype=np.uint8)

    for k, v in LABEL_TO_COLOR.items():
        rgb[mask == k] = v

    return rgb


def mask2class(mask: np.ndarray) -> np.ndarray:
    masking = torch.zeros((mask.shape[0], mask.shape[1]), dtype=torch.uint8)
    for k in LABEL_TO_COLOR.keys():
        masking[mask == k] = 1


def rgb2mask(rgb: np.ndarray) -> np.ndarray:
    rgb = rgb/255.0
    mask = np.zeros((rgb.shape[0], rgb.shape[1]))

    for k, v in LABEL_TO_COLOR.items():
        mask[np.all(rgb == v, axis=2)] = k

    img_mask = Image.fromarray(mask, mode='L')
    # save the mask
    img_mask.save('mask.png')
    return mask

  # transform to uint8 integer label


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


class UAVDataset(Dataset):
    def __init__(self, is_val: bool = False,
                 transform: transforms = None,
                 eval: bool = False,
                 data_dir: str = 'data'):
        self.is_val: bool = is_val
        self.transform: transforms = transform
        self.eval: bool = eval
        self.data_dir: str = data_dir
        self.images: List[torch.Tensor] = []
        self.ground_truth: List[torch.Tensor] = []
        self.image_view: List[np.array] = []
        self.num_labels: int = 8
        if self.is_val:
            self.data_dir = self.data_dir + '/uavid_val'
        else:
            self.data_dir = self.data_dir + '/uavid_train'
        self.idcolor = UAVidColorTransformer()
        self.process_data()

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

    def __process_image(self, image_name: str) -> torch.tensor:
        """
        Convert the image to a tensor and apply the transform
        """
        image = Image.open(image_name)
        self.image_view.append(image)
        if self.transform is not None:
            image = self.transform(image)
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
        if self.transform is not None:
            mask = self.transform(mask)
        mask = np.array(mask, dtype=np.uint8)
        # Remove extra dimensions, if any
        mask = np.squeeze(mask)
        # save the mask as an image
        save_mask = Image.fromarray(mask)
        save_mask.save('mask.png')
        return mask

    def encode_mask(self, mask: np.ndarray) -> np.ndarray:
        """
        Convert a mask to a one-hot encoded tensor
        """
        encoded_mask = self.idcolor.transform(mask)

        return encoded_mask

    def process_data(self):
        """
        """
        folders: List[str] = self.__get_folders()

        for i, folder in enumerate(folders):
            image_folder: List[str] = self.__get_image_folders(folder)
            label_folder: List[str] = self.__get_label_folders(folder)

            if i >= 12:
                break

            for image_name in image_folder:
                image_name: str
                print("image", image_name)
                # get the full directory path
                image_path: str = f'{self.data_dir}/{folder}/Images/{image_name}'
                self.images.append(image_path)
                # image = self.__process_image(image_path)
                # self.images.append(image)

            for label_name in label_folder:
                label_name: str
                # get the full directory path
                label_path: str = f'{self.data_dir}/{folder}/Labels/{label_name}'
                self.ground_truth.append(label_path)
                # label = self.__process_image(label_path)
                # self.ground_truth.append(label)

    def __len__(self) -> int:
        return len(self.images)

    def __getitem__(self, idx: int) -> torch.Tensor:
        image: torch.tensor = self.images[idx]
        image = self.__process_image(image)
        ground_truth: torch.tensor = self.ground_truth[idx]
        ground_truth = self.__process_mask(ground_truth)
        mask = self.encode_mask(ground_truth)

        # convert to long
        image = torch.from_numpy(image).float()
        mask = torch.from_numpy(mask).long()
        # ground_truth = mask2rgb(ground_truth)
        return image, mask
    
    
from torch.utils.data import Dataset
import os
from PIL import Image
    
class UAVSegmentationDataset(Dataset):
    def __init__(self, 
                 data_dir: str,
                 image_processor: SegformerImageProcessor,
                 is_val: bool = False,
                 eval: bool = False,):
        self.is_val: bool = is_val
        self.eval: bool = eval
        self.data_dir: str = data_dir
        self.image_processor: SegformerImageProcessor = image_processor
        self.images: List[torch.Tensor] = []
        self.ground_truth: List[torch.Tensor] = []
        self.image_view: List[np.array] = []
        self.num_labels: int = 8
        if self.is_val:
            self.data_dir = self.data_dir + '/uavid_val'
        else:
            self.data_dir = self.data_dir + '/uavid_train'
        self.idcolor = UAVidColorTransformer()
        self.process_data()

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

    def __process_image(self, image_name: str) -> torch.tensor:
        """
        Convert the image to a tensor and apply the transform
        """
        image = Image.open(image_name)
        self.image_view.append(image)
        if self.transform is not None:
            image = self.transform(image)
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
        if self.transform is not None:
            mask = self.transform(mask)
        mask = np.array(mask, dtype=np.uint8)
        # Remove extra dimensions, if any
        mask = np.squeeze(mask)
        # save the mask as an image
        save_mask = Image.fromarray(mask)
        save_mask.save('mask.png')
        return mask

    def encode_mask(self, mask: np.ndarray) -> np.ndarray:
        """
        Convert a mask to a one-hot encoded tensor
        """
        encoded_mask = self.idcolor.transform(mask)

        return encoded_mask

    def process_data(self):
        """
        """
        folders: List[str] = self.__get_folders()
        # show this as a progress bar
        
        # Wrap the folders loop with tqdm for an overall progress bar.
        for folder in tqdm(folders, desc="Processing folders"):
            image_folder: List[str] = self.__get_image_folders(folder)
            label_folder: List[str] = self.__get_label_folders(folder)
            
            # Optional: add a nested progress bar for images in each folder.
            for image_name in tqdm(image_folder, desc=f"Processing images in {folder}", leave=False):
                image_path: str = f'{self.data_dir}/{folder}/Images/{image_name}'
                self.images.append(image_path)
            
            # Optional: add a nested progress bar for labels in each folder.
            for label_name in tqdm(label_folder, desc=f"Processing labels in {folder}", leave=False):
                label_path: str = f'{self.data_dir}/{folder}/Labels/{label_name}'
                self.ground_truth.append(label_path)

    def __len__(self) -> int:
        return len(self.images)

    def __getitem__(self, idx:int ):

        image_path = self.images[idx]
        image = Image.open(image_path)
        segmentation_map = Image.open(self.ground_truth[idx])

        # randomly crop + pad both image and segmentation map to same size
        encoded_inputs = self.image_processor(image, segmentation_map, return_tensors="pt")

        for k,v in encoded_inputs.items():
          encoded_inputs[k].squeeze_() # remove batch dimension

        return encoded_inputs


