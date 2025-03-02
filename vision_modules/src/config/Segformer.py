# from catalyst import utils
from transformers import SegformerForSemanticSegmentation
from transformers import SegformerFeatureExtractor

import os
from torch.optim import lr_scheduler
from datetime import datetime
import torch



# CLASSES = ('Static','Road','Dynamic',"Clutter")
CLASSES = {'Clutter', 'Building', 'Road', 'Tree', 'Vegetation', 'Moving Car', 'Static Car', 'Human'}

num_classes = len(CLASSES)
classes = CLASSES

BASE_DIR = os.getcwd()
MODELS_DIR = f"{BASE_DIR}/results"
LOGS_DIR = f"{BASE_DIR}/logs"
DATA_DIR = f"{BASE_DIR}/data/uavid"

now = datetime.now()
dt_string = now.strftime("%d_%m_%Y_%H:%M")
experiment_name = "Segformer_{}".format(dt_string)


# training hparam
max_epoch = 40
train_batch_size = 2
val_batch_size = 2

lr = 6e-5 * 8
# scheduler
step = [20, 30]
gamma = 0.2

net_name = "Segformer"
weights_name = "segformer-e{}".format(max_epoch)
weights_path = "model_weights/uavid/{}".format(weights_name)
test_weights_name = "last"

# For callbacks
log_name = 'uavid/{}'.format(weights_name)
monitor = 'val_mIoU'
monitor_mode = 'max'
save_top_k = 1
save_last = True
check_val_every_n_epoch = 1
pretrained_ckpt_path = None #In case of resume training - the path for the pretrained models weight
gpus = 'auto'  # auto means default setting or gpu ids:[0] or gpu nums: 2
enable_checkpointing = None  # whether continue training with the checkpoint, default None


id2label = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 7}
label2id = {v: k for k, v in id2label.items()}
net = SegformerForSemanticSegmentation.from_pretrained(
            "nvidia/mit-b0",
            num_labels=num_classes,
            id2label=id2label,
            label2id=label2id,
        )
net.reduce_labels = False



# # define the optimizer and scheduler
# net_params = utils.process_model_params(net)
# make some default parameters
net_params = net.parameters()
optimizer = torch.optim.AdamW(net_params, lr=lr, amsgrad=False)
lr_scheduler = lr_scheduler.MultiStepLR(optimizer, milestones=step, gamma=gamma)
