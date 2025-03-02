from transformers import SegformerForSemanticSegmentation

def segformer_model(classes:int):
    """
    https://huggingface.co/docs/transformers/en/model_doc/segformer
    Important notes 
    Segformer can take in any size
    """
    model = SegformerForSemanticSegmentation.from_pretrained(
        'nvidia/mit-b0',
        num_labels=len(classes),
    )
    return model