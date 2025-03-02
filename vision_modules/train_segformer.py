import torch
import os 
import pytorch_lightning as pl
from pytorch_lightning.callbacks import ModelCheckpoint
from pathlib import Path
from src.datasets.image_transforms import get_transforms
from pytorch_lightning.loggers import TensorBoardLogger
from src.utils.cfg import py2cfg
from src.lightning.seg_lightning import SegFormerModule
from src.datasets.uav_dataloader import UAVID

config = py2cfg('src/config/Segformer.py')
print(config)
checkpoint_callback = ModelCheckpoint(save_top_k=config.save_top_k, monitor=config.monitor,
                                        save_last=config.save_last, mode=config.monitor_mode,
                                        dirpath=config.weights_path,
                                        filename=config.weights_name)
# Set up the TensorBoard logger
logger = TensorBoardLogger("tb_logs", name="segformer_uav")

if config.pretrained_ckpt_path:
    model = SegFormerModule.load_from_checkpoint(config.pretrained_ckpt_path, config=config)
else:
    model = SegFormerModule(config=config)

trainer = pl.Trainer(devices=config.gpus, max_epochs=config.max_epoch, accelerator='auto',
                        check_val_every_n_epoch=config.check_val_every_n_epoch,
                        callbacks=[checkpoint_callback], strategy='auto',
                        enable_checkpointing=config.enable_checkpointing,precision=32,
                        logger=logger)


trainer.fit(model=model)

# dataset = UAVID(config.DATA_DIR +'/train', mode='train', 
#                 transform=get_transforms(train=True))

# # test a dataset load
# recieved = dataset[0]
# print(recieved['img'].shape, recieved['gt_semantic_seg'].shape,)

# # save as an image 
# image = recieved['img']
# gt = recieved['gt_semantic_seg']

# # save the image
# import PIL

